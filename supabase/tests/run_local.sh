psql -h /tmp -p 5499 -U postgres -qc "drop database if exists t" -qc "create database t"
psql -h /tmp -p 5499 -U postgres -d t -q -v ON_ERROR_STOP=1 -f $(dirname "$0")/local_shim.sql
for f in $(dirname "$0")/../migrations/*.sql; do psql -h /tmp -p 5499 -U postgres -d t -q -v ON_ERROR_STOP=1 -f $f || echo "FAILED $f"; done
psql -h /tmp -p 5499 -U postgres -d t -f $(dirname "$0")/rls_scenarios.sql 2>&1 | grep -v "^CONTEXT\|^LINE\|^ *\^\|^DETAIL\|^PL/pgSQL\|^$"
