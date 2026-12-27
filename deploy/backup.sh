#!/bin/sh
# One compressed copy of the database per run; copies older than 14 days are deleted.
set -eu
mkdir -p backups
file="backups/shop-$(date +%Y%m%d-%H%M%S).sql.gz"
docker compose exec -T db sh -c 'MYSQL_PWD="$MYSQL_PASSWORD" mysqldump --single-transaction --no-tablespaces -u shop shop' | gzip > "$file"
gzip -t "$file"
find backups -name '*.sql.gz' -mtime +14 -delete
echo "saved $file"
