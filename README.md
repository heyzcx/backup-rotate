# backup-rotate

Keep the newest N backup files in a directory and remove the rest — a small,
zero-dependency Python CLI for VPS backup folders that grow forever.

Safety first:

- **Dry-run by default.** Nothing is deleted until you pass `--yes`.
- Only regular files matching the glob pattern in that one directory are
  considered. No recursion, symlinks are skipped.
- The newest backup is always kept, even if it is older than `--max-age-days`,
  so a stale folder never loses its last copy.

## Install

No dependencies. Requires Python 3.8+.

```bash
git clone https://github.com/heyzcx/backup-rotate.git
cd backup-rotate
```

## Usage

```bash
# Preview: keep the 7 newest *.tar.gz files in /var/backups
python3 backup_rotate.py /var/backups --keep 7

# Apply it
python3 backup_rotate.py /var/backups --keep 7 --yes

# Different pattern, plus drop anything older than 30 days
python3 backup_rotate.py ~/backups --pattern 'db-*.sql.gz' --keep 14 --max-age-days 30 --yes
```

Example output:

```text
keep   backup-2026-12-08.tar.gz  (1.6 MB)
keep   backup-2026-12-07.tar.gz  (1.5 MB)
would delete backup-2026-11-30.tar.gz  (1.4 MB)

2 kept, 1 dry-run, would delete (1468006 bytes)
Re-run with --yes to apply.
```

## Cron example

Rotate nightly at 03:30, keeping two weeks of backups:

```cron
30 3 * * * python3 /opt/backup-rotate/backup_rotate.py /var/backups --keep 14 --yes >> /var/log/backup-rotate.log 2>&1
```

## Tests

```bash
python3 -m unittest test_backup_rotate -v
```
