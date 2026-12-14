from django.db import migrations
from django.db.models import Q


CATEGORIES = {
    'security': 'Kiberxavfsizlik',
    'osint': 'OSINT',
    'linux-automation': 'Linux avtomatlashtirish',
    'community': 'Hamjamiyat',
}

PROJECTS = [
    {
        'slug': 'lids',
        'title': 'LIDS',
        'category': 'security',
        'summary': 'Linux serverlarida shubhali faoliyatni kuzatadigan yengil agent.',
        'description': 'LIDS Linux serveridagi xavfsizlik hodisalarini kuzatadi va shubhali faoliyat aniqlanganda Telegram orqali ogohlantiradi.',
        'repository': 'https://github.com/Yescrypt/lids',
    },
    {
        'slug': 'dsips',
        'title': 'DSIPS',
        'category': 'security',
        'summary': 'Linux serverlari uchun shubhali trafikni aniqlash va avtomatik bloklash tizimi.',
        'description': 'DSIPS serverdagi shubhali faoliyatni aniqlaydi, zararli IP manzillarni avtomatik bloklaydi va administratorga xabar beradi.',
        'repository': 'https://github.com/Yescrypt/DSIPS',
    },
    {
        'slug': 'rockyou-uzb',
        'title': 'RockYou UZB',
        'category': 'security',
        'summary': 'O‘zbek tilidagi parol andozalari va parol siyosati bo‘yicha tadqiqot.',
        'description': 'Loyiha mahalliy tildagi zaif parol andozalarini o‘rganish va xavfsiz parol siyosati bo‘yicha xabardorlikni oshirishga qaratilgan.',
        'featured': False,
    },
    {
        'slug': 'persona',
        'title': 'Persona',
        'category': 'security',
        'summary': 'Hisoblar xavfsizligi va parol siyosati bo‘yicha mashg‘ulotlar uchun Go vositasi.',
        'description': 'Persona interaktiv terminal interfeysi va o‘zbekcha yozuvni hisobga oluvchi modulga ega. Loyiha ruxsatli xavfsizlik mashg‘ulotlari va parol siyosatini baholash uchun ishlab chiqilgan.',
        'repository': 'https://github.com/Yescrypt/persona',
    },
    {
        'slug': 'cybersecurityvakansiya',
        'title': 'CyberSecurityVakansiya',
        'category': 'community',
        'summary': 'O‘zbekistondagi kiberxavfsizlik vakansiyalari uchun Telegram kanal va bot.',
        'description': 'Bot kiberxavfsizlik e’lonlarini yig‘adi va saralaydi. Moderatsiyadan o‘tgan e’lonlar Telegram kanalida chiqadi.',
        'demo': 'https://t.me/CyberSecurityVakansiya',
    },
    {
        'slug': 'toolbook',
        'title': 'ToolBook',
        'category': 'security',
        'summary': 'Go va SQLite asosidagi ikki tilli oflayn ma’lumotnoma.',
        'description': 'ToolBook xavfsizlik va terminal buyruqlari ma’lumotnomasini bitta oflayn veb-ilovaga jamlaydi. Unda 8 000 dan ortiq buyruqning o‘zbekcha va inglizcha izohlari bor.',
        'repository': 'https://github.com/Yescrypt/ToolBook',
        'demo': 'https://yescrypt.github.io/ToolBook/',
    },
    {
        'slug': 'auto-apt-update',
        'title': 'Auto-Apt-Update',
        'category': 'linux-automation',
        'summary': 'Debian, Ubuntu va Kali Linux paketlarini yangilashni avtomatlashtiruvchi Bash skripti.',
        'description': 'Skript paket yangilanishlarini tekshiradi, yangilashdan oldin diskdagi bo‘sh joyni baholaydi va natijalarni logga yozadi. Loglarni arxivlash va ish stoli bildirishnomalari ham bor.',
        'repository': 'https://github.com/Yescrypt/Auto-Apt-Update',
    },
    {
        'slug': 'ignorantpro',
        'title': 'IgnorantPro',
        'category': 'osint',
        'summary': 'Ruxsatli OSINT tadqiqoti natijalarini hisobotga jamlaydigan Python CLI.',
        'description': 'IgnorantPro ruxsatli tekshiruvlar uchun telefon raqamiga oid ochiq signallarni umumlashtiradi. Modulli tuzilma topilmalarni tartibli hisobotga ajratishga yordam beradi.',
        'repository': 'https://github.com/Yescrypt/IgnorantPro',
    },
]


def add_projects(apps, schema_editor):
    db = schema_editor.connection.alias
    projects = apps.get_model('projects', 'Project').objects.using(db)
    categories = apps.get_model('projects', 'Category').objects.using(db)

    for entry in PROJECTS:
        matches = Q(slug=entry['slug']) | Q(title__iexact=entry['title'])
        if repository := entry.get('repository'):
            matches |= Q(github_url__iexact=repository)
        if projects.filter(matches).exists():
            continue

        slug = entry['category']
        name = CATEGORIES[slug]
        category = categories.filter(Q(slug=slug) | Q(name=name)).first()
        if category is None:
            category = categories.create(slug=slug, name=name)

        projects.create(
            slug=entry['slug'],
            title=entry['title'],
            category=category,
            short_description=entry['summary'],
            description=f"<p>{entry['description']}</p>",
            github_url=entry.get('repository'),
            demo_url=entry.get('demo'),
            is_featured=entry.get('featured', True),
            is_active=True,
        )


class Migration(migrations.Migration):
    dependencies = [('projects', '0002_project_install_command_project_usage_and_more')]

    operations = [migrations.RunPython(add_projects, migrations.RunPython.noop)]
