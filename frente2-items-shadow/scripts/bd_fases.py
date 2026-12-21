#!/usr/bin/env python3
"""Fases BD local Frente 2 (solo personaje de prueba, reversible).
Uso: bd_fases.py base|glow9|glow13exc|restaurar
"""
import subprocess
import sys
import tempfile
import os

ITEMS = """select i."Id" from data."Item" i
join data."Character" c on c."InventoryId"=i."ItemStorageId"
join data."Account" a on a."Id"=c."AccountId"
where a."LoginName"='test400' and c."CharacterSlot"=0
and i."ItemSlot" in (0,1,2,3,4,5,6,7)"""

SQL = {
    "base": f"""
create table if not exists data.frente2_backup_item as
  select i."Id", i."Level" from data."Item" i where i."Id" in ({ITEMS});
create table if not exists data.frente2_backup_link as
  select l.* from data."ItemOptionLink" l where l."ItemId" in ({ITEMS});
insert into data."Item"
  ("Id","ItemStorageId","DefinitionId","ItemSlot","Durability","Level","HasSkill","SocketCount")
  select gen_random_uuid(), c."InventoryId", d."Id", 1, 255, 0, false, 0
  from data."Character" c join data."Account" a on a."Id"=c."AccountId"
  cross join config."ItemDefinition" d
  where a."LoginName"='test400' and c."CharacterSlot"=0
    and d."Group"=6 and d."Number"=13
    and not exists (select 1 from data."Item" i
      where i."ItemStorageId"=c."InventoryId" and i."ItemSlot"=1);
update data."Item" set "Level"=0 where "Id" in ({ITEMS});
""",
    "glow9": f'update data."Item" set "Level"=9 where "Id" in ({ITEMS});',
    "glow13exc": f"""
update data."Item" set "Level"=13 where "Id" in ({ITEMS});
insert into data."ItemOptionLink" ("Id","ItemOptionId","ItemId","Index","Level")
  select gen_random_uuid(),
    ('00000088-0012-000'||n||'-0000-000000000000')::uuid, i."Id", n, 0
  from data."Item" i cross join (values (3),(6)) v(n)
  where i."Id" in ({ITEMS}) and i."ItemSlot" in (1,2,3,4,5,6)
  and not exists (select 1 from data."ItemOptionLink" l
    where l."ItemId"=i."Id"
    and l."ItemOptionId"=('00000088-0012-000'||n||'-0000-000000000000')::uuid);
insert into data."ItemOptionLink" ("Id","ItemOptionId","ItemId","Index","Level")
  select gen_random_uuid(),
    ('00000088-0013-000'||n||'-0000-000000000000')::uuid, i."Id", n, 0
  from data."Item" i cross join (values (4),(6)) v(n)
  where i."Id" in ({ITEMS}) and i."ItemSlot"=0
  and not exists (select 1 from data."ItemOptionLink" l
    where l."ItemId"=i."Id"
    and l."ItemOptionId"=('00000088-0013-000'||n||'-0000-000000000000')::uuid);
""",
    "restaurar": f"""
delete from data."ItemOptionLink" l where l."ItemId" in ({ITEMS})
  and l."Id" not in (select "Id" from data.frente2_backup_link);
update data."Item" i set "Level"=b."Level"
  from data.frente2_backup_item b where b."Id"=i."Id";
delete from data."Item" i where i."Id" in ({ITEMS}) and i."ItemSlot"=1
  and i."Id" not in (select "Id" from data.frente2_backup_item);
drop table if exists data.frente2_backup_item;
drop table if exists data.frente2_backup_link;
""",
}

SHOW = f"""
select i."ItemSlot", d."Group", d."Number", i."Level",
  (select count(*) from data."ItemOptionLink" l where l."ItemId"=i."Id")
from data."Item" i join config."ItemDefinition" d on d."Id"=i."DefinitionId"
where i."Id" in ({ITEMS}) order by i."ItemSlot";
"""


def main():
    fase = sys.argv[1]
    sql = SQL[fase] + SHOW
    with tempfile.NamedTemporaryFile("w", suffix=".sql", delete=False,
                                     dir="/tmp") as f:
        f.write(sql)
        path = f.name
    os.chmod(path, 0o644)
    r = subprocess.run(
        ["su", "postgres", "-c",
         f"/home/hatch/workspace/openmu-test/tools/pgvenv/lib/python3.12/site-packages/pgserver/pginstall/bin/psql -h 127.0.0.1 -d openmu -v ON_ERROR_STOP=1 -At -f {path}"],
        capture_output=True, text=True)
    print(r.stdout)
    print(r.stderr, file=sys.stderr)
    sys.exit(r.returncode)


if __name__ == "__main__":
    main()
