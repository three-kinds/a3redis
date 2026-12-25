# a3redis

English | [简体中文](README_ZH.md)

`a3redis` is a lightweight convention layer over [redis-py](https://github.com/redis/redis-py). It does not try to hide Redis — it standardizes how your codebase connects to and operates on one or many Redis deployments (standalone, sentinel, cluster).

## Features

* **Config-driven client management**: register multiple named Redis instances of different deployment types in one place, and fetch them anywhere with `RedisClientFactory.get_rdb(name)`. If nothing is configured, a lazy default client for `redis://localhost:6379/0` is used.
* **Sentinel-aware**: for sentinel deployments the master/slave is resolved through the Sentinel, and when a cached master stops responding (e.g. after a failover) the connection is transparently re-resolved.
* **Object-style structures**: `String`, `List`, `Set`, `Hash`, `SortedSet` and `HyperLogLog` bind a `main_key` to operations and carry lifecycle helpers (`delete`, `exists`, `expire`), so business code reads in terms of structures rather than raw commands.
* **Small extras**: `Script` for Lua, `Publisher`/`Subscriber` for pub/sub, `ControlPanel` for server introspection.

> **Note**: the structures assume `decode_responses=True` in the client configuration (as in all examples below).

## A note on deployment modes

This library grew out of a wish that "code never changes, only config does" when moving between standalone, sentinel, and cluster. Real-world use showed that promise cannot be kept — not by this library, but by Redis itself:

* **Cluster** routes commands by hash slot: multi-key commands, Lua scripts, transactions, and blocking commands only work when all their keys land in the same slot — or not at all.
* **Sentinel master/replica**: replicas are read-only, and replication lag means reads may briefly return stale data.

`a3redis` unifies connection management and API style across modes, and single-key commands — the vast majority — work unchanged. What it cannot do is make mode-specific semantics disappear; that judgement stays with the developer. Design and test against the deployment you actually run.

## Requirements

* Python >= 3.11
* redis-py >= 8.2

## Installation

```shell
pip install a3redis
```

## Usage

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

    # None falls back to the lazy default redis://localhost:6379/0
    localhost_anonymous_rdb = None
    standalone_rdb = RedisClientFactory.get_rdb(RedisMode.Standalone)
    sentinel_rdb = RedisClientFactory.get_rdb(RedisMode.Sentinel)
    cluster_rdb = RedisClientFactory.get_rdb(RedisMode.Cluster)

    # single-key operations like these work identically across all modes
    for rdb in [localhost_anonymous_rdb, standalone_rdb, sentinel_rdb, cluster_rdb]:
        user = User(id="123", rdb=rdb)
        user.set_username("tom")
        user.get_username()
        user.delete()
```
