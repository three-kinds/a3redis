# a3redis

[English](README.md) | 简体中文

`a3redis` 是 [redis-py](https://github.com/redis/redis-py) 之上的轻量约定层。它不试图隐藏 Redis 本身——它统一的是：你的代码如何连接、以及如何操作一套或多套 Redis 部署（单体、哨兵、集群）。

## 特性

* **配置驱动的客户端管理**：在一个地方注册多个、任意部署类型的命名 Redis 实例，在代码任意位置用 `RedisClientFactory.get_rdb(name)` 获取；完全没有配置时，懒加载一个默认的 `redis://localhost:6379/0` 连接。
* **哨兵感知**：哨兵部署下通过 Sentinel 解析主/从节点；缓存的主节点失效时（如 failover 之后），会自动重新解析。
* **面向对象的数据结构**：`String`、`List`、`Set`、`Hash`、`SortedSet`、`HyperLogLog` 把 `main_key` 与操作绑定在一起，并携带生命周期操作（`delete`、`exists`、`expire`），业务代码面向结构而不是裸命令。
* **小工具**：`Script`（Lua 脚本）、`Publisher`/`Subscriber`（发布订阅）、`ControlPanel`（服务端信息查看）。

> **注意**：数据结构类假定客户端配置中开启了 `decode_responses=True`（下文示例均如此）。

## 关于部署模式的说明

这个库诞生于一个愿望："代码不变、只改配置"，在单体、哨兵、集群之间随意切换。实际使用证明这个愿望兑现不了——不是这个库实现得不好，而是 Redis 本身如此：

* **集群**按 hash slot 路由命令：multi-key 命令、Lua 脚本、事务、阻塞命令，只有当所有 key 落在同一个 slot 时才能工作——有些干脆不支持。
* **哨兵主从**：从节点只读，且存在复制延迟，读可能短暂读到旧数据。

`a3redis` 统一了连接管理和 API 风格，绝大多数的单 key 命令在各模式下行为一致。它做不到的是抹平部署模式之间的语义差异——这部分判断要由开发者自己把握。请针对实际运行的部署模式设计和测试。

## 环境要求

* Python >= 3.11
* redis-py >= 8.2

## 安装

```shell
pip install a3redis
```

## 使用

```python
CONF = {
    "standalone": {
        "mode": "standalone",
        "init": {
            "host": "standalone-redis-master",
            "port": 6379,
            "db": 0,
            "password": "standalone",
            "decode_responses": True,
        },
    },
    "sentinel": {
        "mode": "sentinel",
        "init": {
            "sentinels": [
                ["sentinel-redis-node-0.sentinel-redis-headless", 26379],
                ["sentinel-redis-node-1.sentinel-redis-headless", 26379],
                ["sentinel-redis-node-2.sentinel-redis-headless", 26379],
            ],
            "sentinel_kwargs": {"password": "sentinel"},
            "password": "sentinel",
            "db": 1,
            "decode_responses": True,
        },
        "runtime": {"service_name": "my-master"},
    },
    "cluster": {
        "mode": "cluster",
        "init": {
            "host": "cluster-redis-cluster",
            "port": 6379,
            "password": "cluster",
            "decode_responses": True,
        },
    },
}


from a3redis.bases import RedisClientFactory, RedisMode
from a3redis.structures import Hash


class User(Hash):
    main_key = "user:{id}"
    _hkey_username = "username"

    def get_username(self) -> str:
        return self.get_member_by_key(self._hkey_username)

    def set_username(self, username: str):
        self.set_member(self._hkey_username, username)


if __name__ == "__main__":
    RedisClientFactory.init_redis_clients(conf=CONF)

    # None 会回落到懒加载的默认连接 redis://localhost:6379/0
    localhost_anonymous_rdb = None
    standalone_rdb = RedisClientFactory.get_rdb(RedisMode.Standalone)
    sentinel_rdb = RedisClientFactory.get_rdb(RedisMode.Sentinel)
    cluster_rdb = RedisClientFactory.get_rdb(RedisMode.Cluster)

    # 这类单 key 操作在所有部署模式下行为一致
    for rdb in [localhost_anonymous_rdb, standalone_rdb, sentinel_rdb, cluster_rdb]:
        user = User(id="123", rdb=rdb)
        user.set_username("tom")
        user.get_username()
        user.delete()
```
