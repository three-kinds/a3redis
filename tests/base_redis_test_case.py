import unittest

import redis

from a3redis.bases import RedisClientFactory, RedisMode
from a3redis.bases.redis_client_factory import DEFAULT_NAME

ALL_CONF = {
    # 还有一个默认的redis://127.0.0.1:6379/0，没有明写
    RedisMode.Standalone: {
        "mode": RedisMode.Standalone,
        "init": {
            "host": "127.0.0.1",
            "port": 6380,
            "db": 0,
            "password": RedisMode.Standalone,
            "decode_responses": True,
        },
    },
    RedisMode.Sentinel: {
        "mode": RedisMode.Sentinel,
        "init": {
            "sentinels": [
                ("127.0.0.1", 26379),
                ("127.0.0.1", 26380),
                ("127.0.0.1", 26381),
            ],
            "sentinel_kwargs": {"password": RedisMode.Sentinel},
            "password": RedisMode.Sentinel,
            "db": 1,
            "decode_responses": True,
        },
        "runtime": {"service_name": "my-master"},
    },
    RedisMode.Cluster: {
        "mode": RedisMode.Cluster,
        "init": {
            "host": "127.0.0.1",
            "port": 6381,
            "password": RedisMode.Cluster,
            "decode_responses": True,
        },
    },
}


class BaseRedisTestCase(unittest.TestCase):
    rdb: redis.Redis | redis.RedisCluster
    redis_name = DEFAULT_NAME

    @classmethod
    def setUpClass(cls):
        RedisClientFactory.init_redis_clients(ALL_CONF)

    def setUp(self) -> None:
        class_rdb = getattr(self, "rdb", None)
        self.rdb = class_rdb or RedisClientFactory.get_rdb(self.redis_name)

    def tearDown(self) -> None:
        if self.redis_name != RedisMode.Cluster:
            self.rdb.flushdb()
