schema_version = "1.4"

[task]
name = "innodata/SLUG"
authors = [{ name = "Byte brigade", email = "support+innodata@hack2skill.com" }]
description = "TITLE"
keywords = ["coding-task-factory", "zod", "typescript", "feature"]

[metadata]
repo = "REPO_URL"
base_commit = "BASE_COMMIT"
source_commit = "SOURCE_COMMIT"
license = "MIT"
language = "typescript"
test_runner = "vitest"
category = "programming"

[verifier]
timeout_sec = 900
environment_mode = "shared"

[environment]
workdir = "/app"
network_mode = "public"
cpus = 2
memory_mb = 4096

[agent]
timeout_sec = 1800

[solution]
