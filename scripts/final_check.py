import sqlite3, os
c = sqlite3.connect('hipercolchonerias.db')
print('built_at:', c.execute("select value from meta where key='built_at_utc'").fetchone()[0])
print('size MB:', round(os.path.getsize('hipercolchonerias.db') / 1048576, 1))
print('views:', [r[0] for r in c.execute("select name from sqlite_master where type='view' order by name")])
print('tables:', [r[0] for r in c.execute("select name from sqlite_master where type='table' order by name")])
c.close()
