# Oultris · Security Portfolio

Django REST Framework va React/Vite asosidagi Omadbek Xusanboyevning shaxsiy portfeli. Saytda ish tajribasi, tanlangan loyihalar, CV va bog‘lanish ma’lumotlari jamlangan.

**CV.** Saytdagi [`/resume`](http://127.0.0.1:5173/resume) sahifasidan PDF shaklidagi CV’ni ochish mumkin.

Ommaviy Django API faqat sayt ma’lumotlari va loyihalarni o‘qish uchun xizmat qiladi. Aloqa sahifasidan bevosita email yoki professional profilga o‘tish mumkin.

## Lokal ishga tushirish

Backend uchun Python 3.12 va PostgreSQL ishlatiladi. `backend/.env` joyida `SECRET_KEY`, `DEBUG=True`, `FRONTEND_URL=http://localhost:5173` va mavjud bazaning `DB_*` sozlamalarini belgilang. `DATABASE_URL` mavjud bo‘lsa, backend shu ulanishni tanlaydi. Tiklanadigan bazada migratsiyadan oldin zaxira va avval qo‘llangan migratsiyalarni tekshiring.

```sh
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py check
python manage.py migrate
python manage.py runserver
```

```sh
cd frontend
npm ci
npm run dev
```

## Vercel preview

Bir repodan ikkita Vercel project yarating. Frontend uchun Root Directory `frontend` va Vite preset, backend uchun Root Directory `backend` va Django preset ishlatiladi. Django entrypoint `config.wsgi.application`. Vite routing uchun `frontend/vercel.json` deep linklarni SPA’ga yo‘naltiradi.

| Project | Environment |
| --- | --- |
| Backend | `SECRET_KEY`, `DEBUG=False`, `DATABASE_URL`, `REDIS_URL`, `FRONTEND_URL`, `ALLOWED_HOSTS` |
| Django media xotirasi | `MEDIA_BUCKET`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY`, `AWS_S3_REGION_NAME`. S3-compatible storage uchun kerak bo‘lsa `AWS_S3_ENDPOINT_URL` |
| Frontend | `VITE_API_URL=https://<backend-host>/api/v1` |

`FRONTEND_URL` frontendning to‘liq HTTPS origin’i. Preview va production uchun mos qiymatlarni belgilang. Qo‘shimcha ruxsat etilgan originlar bo‘lsa, `CORS_ALLOWED_ORIGINS` yoki `CSRF_TRUSTED_ORIGINS` ga vergul bilan ajratib kiriting. `ALLOWED_HOSTS` faqat hostname’lardan iborat. Reverse proxy orqali Vercel’dan tashqarida ishlaganda, proxy kiruvchi header’larni qayta yozishini tekshirib `TRUST_HTTPS_PROXY` va `CLIENT_IP_META_KEY` ni sozlang.

Yangi PostgreSQL bazasiga backend sozlamalari bilan `python manage.py migrate` buyrug‘ini qo‘llang. Loyiha yozuvlari migratsiya orqali yaratiladi. Mavjud bazani ko‘chirsangiz, zaxirani alohida bazaga tiklab, `python manage.py migrate --plan` bilan sxema tarixini tekshiring. Bazadagi media yozuvlariga mos fayllarni bucket’ning `media/` prefiksiga nusxalang. Preview’da loyiha ro‘yxati, batafsil sahifalar va `/resume` sahifasidagi PDF’ni sinang.

- [Django on Vercel](https://vercel.com/docs/frameworks/full-stack/django)
- [Vercel monorepos](https://vercel.com/docs/monorepos)
- [Django deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/)
