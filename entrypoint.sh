#!/bin/sh
set -e

echo "Entrypoint: aguardando banco de dados..."
if [ -n "${DB_HOST}" ]; then
  while ! pg_isready -h "${DB_HOST}" -p "${DB_PORT:-5432}" -U "${DB_USER:-postgres}" >/dev/null 2>&1; do
    echo "Aguardando Postgres em ${DB_HOST}:${DB_PORT:-5432}..."
    sleep 1
  done
fi

echo "Rodando migrations..."
python manage.py migrate --noinput

echo "Coletando arquivos estáticos..."
python manage.py collectstatic --noinput || true

exec "$@"
