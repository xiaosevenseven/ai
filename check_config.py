from document_api.config import AppConfig

config = AppConfig()


print(config.app_name)
print(config.upstream_base_url)

print(
    config.concurrency,
    type(config.concurrency),
)

print(
    config.docs_enabled,
    type(config.docs_enabled),
)