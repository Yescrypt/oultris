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

## Vercel Services

Vercel’da `Yescrypt/oultris` reposini bitta loyiha sifatida import qiling. **Root Directory** uchun `./`, **Application Preset** uchun **Services** ni tanlang. Django `/api/*` so‘rovlarini qabul qiladi. Vite sayt sahifalari, CV va muqovalarni taqdim etadi. Brauzer API’ga shu domenning `/api/v1` manzili orqali murojaat qiladi.

Deploy bosishdan oldin loyiha Environment Variables bo‘limiga quyidagilarni kiriting.

| Nomi | Qiymati |
| --- | --- |
| `SECRET_KEY` | Django uchun maxfiy, yangi kalit. Terminalda `openssl rand -hex 32` bilan yarating. |
| `DATABASE_URL` | PostgreSQL ulanishi. Masalan, Vercel Marketplace’dan Neon’ni ulang. |
| `REDIS_URL` | So‘rovlar sonini cheklash uchun Redis ulanishi. Vercel Marketplace’dagi Upstash Redis integratsiyasi bu o‘zgaruvchini qo‘shadi. Qo‘lda kiritsangiz, Redis TLS ulanish manzilini ishlating. |
| `DEBUG` | `False`. Standart qiymat ham `False`. |

Production deploy uchun o‘zgaruvchilarni **Production** muhitiga qo‘shing. Preview uchun alohida ulanish qiymatlarini sozlang. Environment qiymatlari o‘zgarsa, yangi deploy ishga tushiring.

Portfolio muqovalari va CV frontend bilan birga joylanadi. Eski bazadan media fayllarni saqlab qolish kerak bo‘lsa, `MEDIA_BUCKET`, `AWS_ACCESS_KEY_ID`, `AWS_SECRET_ACCESS_KEY` va `AWS_S3_REGION_NAME` ni kiriting hamda tegishli fayllarni bucket’ning `media/` prefiksiga nusxalang. S3-compatible xizmat uchun kerak bo‘lsa `AWS_S3_ENDPOINT_URL` ni kiriting. Vercel deployment hostlari avtomatik olinadi. Boshqa hostname orqali Django’ga murojaat qilinsa, uni `ALLOWED_HOSTS` ga qo‘shing.

### PostgreSQL bazasini tayyorlash

Yangi bazada migratsiyani bir marta ishlating. Sakkizta portfolio yozuvi migratsiyada yaratiladi. Mavjud bazani ko‘chirsangiz, avval zaxirani alohida bazaga tiklab, `manage.py migrate --plan` bilan sxema tarixini tekshiring.

Vercel CLI’da hisobingizga kirib, repozitoriy ildizida loyihani ulang. Quyidagi buyruqlar lokal Python 3.12 orqali migratsiyani Vercel loyihasidagi Production sozlamalari bilan bajaradi. CLI orqali olinmaydigan maxfiy qiymatlarni terminal muhitiga o‘zingiz kiriting.

```sh
vercel link
python3.12 -m venv backend/.venv
backend/.venv/bin/python -m pip install -r backend/requirements.txt
vercel env run -e production -- backend/.venv/bin/python backend/manage.py migrate --noinput
```

Ikkala xizmatni lokalda sinash uchun repozitoriy ildizida `vercel dev -L` buyrug‘ini ishga tushiring. Deploydan keyin `/api/v1/projects/`, `/projects/ignorantpro` va `/resume` sahifalarini tekshiring.

- [Vercel Services](https://vercel.com/docs/services)
- [Vercel Environment Variables](https://vercel.com/docs/environment-variables)
- [Django on Vercel](https://vercel.com/docs/frameworks/full-stack/django)
