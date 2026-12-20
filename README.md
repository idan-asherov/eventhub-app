<div dir="rtl">

# EventHub

מערכת רישום לאירועים: אתר (Flask), API (Flask + MongoDB) ומסד נתונים, כולם בקונטיינרים.

> סטטוס: שלב 1 הושלם (אפליקציה וקונטיינרים). שאר הסעיפים (AWS, pipeline, Kubernetes) יתווספו עם כל שלב.

## ארכיטקטורה

    דפדפן --HTTP--> web (Flask, פורט 8085) --HTTP--> api (Flask) --> MongoDB
                                  (api ו-mongo ברשת פנימית של compose)

- `web` מדבר **רק** עם ה-API. הוא לא מכיר את מסד הנתונים.
- רק `web` חשוף החוצה. `api` ו-`mongo` נגישים רק ברשת הפנימית.
- כל שירות רץ כמשתמש לא-root, ולכל שירות יש בדיקת תקינות (`/health`).

## הרצה מקומית

דרישות: Docker עם Docker Compose.

    git clone https://github.com/idan-asherov/eventhub-app.git
    cd eventhub-app
    cp .env.example .env
    docker compose up -d --build

האתר זמין ב-`http://localhost:8085` (הפורט נקבע ב-`WEB_PORT`).

לעצירה: `docker compose down`. כדי למחוק גם את נתוני המסד: `docker compose down -v`.

## משתני סביבה

הקובץ `.env.example` נמצא בגיט ומכיל ערכי ברירת מחדל מתועדים. את `.env` האמיתי יוצרים בהעתקה (`cp .env.example .env`), והוא לא נכנס לגיט.

| משתנה | שירות | חובה | תיאור |
| --- | --- | --- | --- |
| `MONGO_URI` | api | כן | כתובת MongoDB. ב-compose: `mongodb://mongo:27017` |
| `MONGO_DB` | api | כן | שם מסד הנתונים |
| `API_URL` | web | כן | כתובת ה-API. ב-compose: `http://api:8000` |
| `WEB_PORT` | compose | לא | הפורט של האתר במארח. ברירת מחדל 8085 |

שירות שחסר לו משתנה חובה לא עולה, ומדפיס הודעה ברורה במקום לרוץ במצב שבור.

## איך משתמשים באפליקציה

1. פותחים `http://localhost:8085/admin` ויוצרים אירוע (כותרת, תאריך ושעה, מקום, תיאור).
2. בדף הבית רואים את רשימת האירועים לפי תאריך.
3. לוחצים על אירוע, ממלאים שם ואימייל ושולחים. מתקבלת הודעת הצלחה.
4. הרשמה חוזרת של אותו אימייל לאותו אירוע נדחית.
5. בדף `/admin` רואים לכל אירוע את רשימת הנרשמים.

דף הניהול ללא אימות בכוונה, כי דרישות הפרויקט לא כוללות זאת.

## ה-API

| שיטה | נתיב | תיאור | תגובות |
| --- | --- | --- | --- |
| `GET` | `/health` | בדיקת תקינות | 200 |
| `POST` | `/events` | יצירת אירוע (`title`, `date`, `location`, `description`) | 201, 400 |
| `GET` | `/events` | רשימת אירועים לפי תאריך | 200 |
| `POST` | `/events/<id>/register` | הרשמה (`name`, `email`) | 201, 400, 404, 409 |
| `GET` | `/events/<id>/attendees` | רשימת נרשמים | 200, 404 |

התאריך בפורמט ISO 8601, למשל `2027-01-20T18:00`.

## בדיקות

הבדיקות רצות בלי מסד נתונים אמיתי (ה-API משתמש ב-`mongomock`, ה-web ב-API מדומה).

    cd api
    python3 -m venv .venv && source .venv/bin/activate
    pip install -r requirements-dev.txt
    python -m pytest

אותו דבר בתיקיית `web`.

## הערות והחלטות

- גרסת המסד היא `mongo:4.4`, כי שרת הפיתוח אינו תומך בהוראות AVX שנדרשות מ-MongoDB 5 ומעלה. הגרסה נשמרת זהה בכל הסביבות.
- אין אימות בדף הניהול (ראו למעלה).

## תשתית כקוד (AWS)

התשתית נבנית בשני שלבים: Terraform יוצר משאבים ב-AWS, ו-Ansible מתקין ומגדיר תוכנה על השרתים. הכל נמצא בתיקייה `infra/`.

- `infra/terraform/`: רשת (VPC, subnet ציבורי, Internet Gateway, טבלת ניתוב), קבוצות אבטחה, מפתח SSH, שני שרתי EC2 (Jenkins ו-k3s), שני מאגרי ECR (`eventhub-api`, `eventhub-web`), bucket פרטי ב-S3 לגיבויים, ו-IAM Role עם הרשאות מינימליות.
- `infra/ansible/`: `inventory.sh` קורא את ה-outputs של Terraform ובונה את רשימת השרתים. ה-roles: `base`, `docker`, `jenkins`, `k3s`. ה-playbook `site.yml` idempotent: הרצה חוזרת לא משנה דבר.
- אזור: `eu-central-1` (Frankfurt). אין NAT Gateway (יקר ולא נחוץ).

## פורטים פתוחים ולמה

| שרת | פורט | מקור מורשה | סיבה |
| --- | --- | --- | --- |
| Jenkins | 22 (SSH) | כתובת המנהל בלבד (`admin_cidr`) | ניהול ו-Ansible |
| Jenkins | 8080 | כתובת המנהל בלבד | ממשק Jenkins |
| k3s | 22 (SSH) | כתובת המנהל בלבד | ניהול ו-Ansible |
| k3s | 6443 | כתובת המנהל בלבד | Kubernetes API |
| k3s | 80 | כולם | גישה לאתר |

כל התעבורה היוצאת מותרת (הורדת חבילות ו-images). אין פורטים אחרים פתוחים.

## הקמת AWS מאפס

דרישות מוקדמות: חשבון AWS, משתמש IAM עם הרשאות EC2, S3, ECR ו-IAM, ו-`aws`, `terraform` (גרסה 1.5 ומעלה) ו-`ansible` מותקנים. מפתחות AWS נשמרים רק במחשב המריץ (`aws configure`) ולעולם לא בגיט.

    aws configure --profile eventhub
    ssh-keygen -t ed25519 -f ~/.ssh/eventhub -C eventhub
    cd infra/terraform
    echo 'admin_cidr = "<כתובת-ה-IP-שלך>/32"' > terraform.tfvars
    terraform init
    terraform plan -out=eventhub.tfplan
    terraform apply eventhub.tfplan
    cd ../ansible
    ansible-playbook site.yml

הרצה שנייה של `ansible-playbook site.yml` אמורה להסתיים ב-`changed=0`. בסיום העבודה מוחקים את הכל כדי לעצור את החיוב:

    cd ../terraform
    terraform destroy

הקבצים `terraform.tfvars`, `*.tfplan`, `*.tfstate` ומפתחות ה-SSH אינם נכנסים לגיט.

## עלויות AWS (הערכה)

| רכיב | עלות בקירוב |
| --- | --- |
| שרת Jenkins (t3.medium) | 0.048 דולר לשעה |
| שרת k3s (t3.small) | 0.024 דולר לשעה |
| שני השרתים יחד | כ-0.07 דולר לשעה, בתוספת דיסקים וכתובות IPv4 |
| VPC, subnet, Security Groups, IAM | חינם |
| ECR ו-S3 | סנטים בודדים בנפח הפרויקט |

לכן שרתים מורצים רק בזמן עבודה, ו-`terraform destroy` מבוצע בסוף כל מפגש. אם נשארים דלוקים 24/7, העלות כ-50 דולר לחודש. העלות בפועל תתועד כאן אחרי ההרצה המלאה.

## יושלם בשלבים הבאים

- ה-pipeline שלב אחרי שלב
- Kubernetes ו-ArgoCD
- עלות AWS בפועל (אחרי ההרצה המלאה)

</div>
