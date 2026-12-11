#!/bin/sh
# usage: psql.sh "SQL"
kubectl -n backbone exec -i postgres-0 -c postgres -- sh -c "psql -U \"\$POSTGRES_USER\" -d healthdemo -At -F \"|\" -c \"\$1\"" sh "$1"
