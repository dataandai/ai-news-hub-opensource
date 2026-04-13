# 🔒 Biztonsági Változások Dokumentáció

**Dátum:** 2025-12-17  
**Verzió:** Security Hardening v1.0

---

## Mi Változott?

### 1. Agent Végpontok Védelme

**Korábban:** Bárki triggerelhette az agenteket (API quota kihasználás kockázat)  
**Most:** Minden agent végpont admin authentikációt igényel

| Végpont | Hozzáférés |
|---------|------------|
| `/run-scout` | 🔒 Admin only |
| `/run-medical-ai` | 🔒 Admin only |
| `/run-chemistry` | 🔒 Admin only |
| `/run-science` | 🔒 Admin only |
| `/run-coding` | 🔒 Admin only |
| `/run-arxiv` | 🔒 Admin only |
| `/run-china-ai` | 🔒 Admin only |
| `/run-north-america` | 🔒 Admin only |
| `/run-social-science` | 🔒 Admin only |
| `/run-event-assistant` | 🔒 Admin only |
| `/run-explainer` | 🔒 Admin only |
| `/run-editor-assignment` | 🔒 Admin only |
| `/run-editorial` | 🔒 Admin only |
| `/run-editorial-synthesizer` | 🔑 Admin VAGY Premium/Custom előfizető |
| `/trigger-*` végpontok | 🔒 Admin only |
| `DELETE /articles/{id}` | 🔒 Admin only |

### 2. Adatbázis Portok Elrejtése

**Korábban:** PostgreSQL (5432), Qdrant (6333), Redis (6379) nyilvánosan elérhetőek  
**Most:** Csak belső Docker hálózaton keresztül elérhetőek

### 3. Titkos Kulcsok Validálása

**Korábban:** Gyenge default kulcsok működtek production-ben  
**Most:** A szerver NEM INDUL EL gyenge kulcsokkal production módban

**Kötelező környezeti változók production-ben:**
```env
ENVIRONMENT=production
SECRET_KEY=<min. 32 karakter>
TWO_FACTOR_ENCRYPTION_KEY=<min. 32 karakter>
```

### 4. Default Admin Letiltva Production-ben

**Korábban:** `admin:admin123` automatikusan létrejött  
**Most:** Production módban NEM jön létre default admin

---

## Hogyan Használd Ezentúl?

### Agent Triggerelés (Admin Panel)

1. Menj a `https://theainewshub.com/admin` oldalra
2. Lépj be az admin felhasználóval
3. Add meg a 2FA kódot
4. Használd a Grandmaster vagy más agent triggereket a dashboardon

### Agent Triggerelés (API-n keresztül)

Ha API-n keresztül akarsz agentet triggerelni:

```bash
# 1. Szerezz access tokent
TOKEN=$(curl -s -X POST https://theainewshub.com/api/auth/login \
  -H "Content-Type: application/json" \
  -d '{"username":"admin","password":"<jelszó>"}' | jq -r '.access_token')

# 2. Triggerd az agentet a tokennel
curl -X POST https://theainewshub.com/run-scout \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{}'
```

### Grandmaster (Editorial Synthesizer) - Fizetős Felhasználók

A Grandmaster agent elérhető:
- **Admin** felhasználóknak
- **Custom** vagy **Premium** előfizetéssel rendelkező felhasználóknak

Fizetős felhasználó triggerelhet:
```bash
curl -X POST https://theainewshub.com/run-editorial-synthesizer \
  -H "Authorization: Bearer <user_token>" \
  -H "Content-Type: application/json" \
  -d '{"topic": "AI trends", "goal": "Write comprehensive analysis"}'
```

---

## Adatbázis Backup

Automatikus backup script lett létrehozva:

**Manuális futtatás:**
```bash
ssh root@theainewshub.com "/opt/app/scripts/backup_postgres.sh"
```

**Automatikus napi backup beállítása:**
```bash
ssh root@theainewshub.com "crontab -e"
# Add hozzá: 0 3 * * * /opt/app/scripts/backup_postgres.sh
```

**Backup visszaállítása:**
```bash
gunzip -c /opt/app/backups/ainews_backup_XXXXXXXX.sql.gz | \
docker exec -i ai-news-db psql -U ainews_user -d ainews
```

---

## Hibaelhárítás

### "Not authenticated" hiba
- Ellenőrizd, hogy be vagy-e jelentkezve
- Ellenőrizd, hogy admin szerepköröd van-e
- Token lejárhatott - jelentkezz be újra

### "Premium subscription required" hiba (Grandmaster)
- Ez a végpont csak Custom/Premium előfizetőknek elérhető
- Az előfizető `subscription_status`-ának `active`-nak kell lennie

### Szerver nem indul
- Ellenőrizd a `.env` fájlt - `SECRET_KEY` és `TWO_FACTOR_ENCRYPTION_KEY` szükséges
- Ellenőrizd: `ENVIRONMENT=production` esetén kötelezőek az erős kulcsok

---

## Biztonsági Kulcsok (Csak Referencia)

A szerveren beállított kulcsok:
- `SECRET_KEY`: beállítva ✅
- `TWO_FACTOR_ENCRYPTION_KEY`: beállítva ✅
- `ENVIRONMENT=production`: beállítva ✅

**⚠️ SOHA ne oszd meg ezeket a kulcsokat és ne commitold git-be!**

---

## Fájlok Amik Változtak

| Fájl | Változás |
|------|----------|
| `backend/auth.py` | SECRET_KEY validálás + `get_current_premium_or_admin` |
| `backend/two_factor.py` | 2FA kulcs validálás |
| `backend/database.py` | Default admin letiltva production-ben |
| `backend/main.py` | Trigger végpontok védelme |
| `backend/routers/agents.py` | Agent végpontok védelme |
| `docker-compose.yml` | Port exposing eltávolítva |
| `scripts/backup_postgres.sh` | ÚJ - automatikus backup |
| `nginx_security_geo.conf` | ÚJ - geolokáció config (opcionális) |
