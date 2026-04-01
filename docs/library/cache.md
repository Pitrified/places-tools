# Cache

The `places_tools.cache` package provides file-backed JSON caching with optional TTL expiry.

## CacheStore

`CacheStore[T]` is a generic, filesystem-backed cache. Each entry is stored as a JSON file in the configured folder. Keys are sanitized to filesystem-safe names.

Features:

- **TTL support** - optional `ttl_seconds` parameter; expired entries return `None` on `get()`.
- **Auto-creates folders** - the cache directory is created on first write.
- **Type-safe** - generic over the cached value type.

```python
from places_tools.cache.cache_store import CacheStore

store: CacheStore[dict] = CacheStore(cache_fol=Path("/tmp/cache"))
store.set("my-key", {"data": 42})
value = store.get("my-key")  # {"data": 42}
store.invalidate("my-key")
```

## Specialised caches

**`FindPlaceCache`** - wraps `CacheStore[dict]` for Find Place API responses, keyed by query string.

**`PlaceCache`** - wraps `CacheStore[dict]` for Place Details responses, keyed by `place_id` and the requested field set.
