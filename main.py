import os
import io
import re
import json
import socket
import threading
import hashlib
import webbrowser
import urllib.request
import urllib.error
from datetime import datetime
from urllib.parse import urlparse, quote

from kivy.clock import Clock

from kivy.app import App
from kivy.core.window import Window
from kivy.metrics import dp, sp
from kivy.storage.jsonstore import JsonStore
from kivy.uix.screenmanager import ScreenManager, Screen, SlideTransition
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.scrollview import ScrollView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.spinner import Spinner
from kivy.uix.textinput import TextInput
from kivy.uix.widget import Widget
from kivy.graphics import Color, Rectangle, RoundedRectangle
from kivy.uix.popup import Popup
from kivy.uix.progressbar import ProgressBar
from kivy.uix.image import Image as KivyImage
from kivy.core.image import Image as CoreImage

try:
    import fitz  # PyMuPDF
except ImportError:
    fitz = None

import arabic_reshaper
from bidi.algorithm import get_display


# ==========================================
# إعدادات النافذة والخطوط
# ==========================================

Window.size = (420, 820)
Window.minimum_width = 340
Window.minimum_height = 600

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(BASE_DIR, "assets")

ARABIC_FONT = os.path.join(ASSETS, "NotoNaskhArabic-Regular.ttf")
LATIN_FONT = os.path.join(ASSETS, "Inter-Regular.ttf")

# عنوان خادم FastAPI.
# على الحاسوب: http://127.0.0.1:8000
# على محاكي أندرويد: http://10.0.2.2:8000
# على هاتف حقيقي: عنوان IP للحاسوب داخل الشبكة، مثل http://192.168.1.10:8000
API_BASE_URL = os.getenv(
    "UNIVERSITY_API_URL",
    "http://192.168.0.155:8000"
).rstrip("/")


# ==========================================
# الترجمات
# ==========================================

TRANSLATIONS = {
    "ar": {
        "app_name": "المكتبة الجامعية",
        "profile": 'الملف الشخصي',
        "profile_name": 'الاسم واللقب',
        "profile_first_name": 'الاسم',
        "profile_last_name": 'اللقب',
        "profile_university_number": 'رقم التسجيل الجامعي',
        "profile_email": 'البريد الإلكتروني',
        "profile_status": 'حالة الحساب',
        "profile_approved": 'مقبول',
        "profile_pending": 'قيد المراجعة',
        "profile_inactive": 'غير مفعل',
        "profile_unknown": 'غير محددة',
        "profile_favorites_count": 'عدد الدروس المفضلة',
        "profile_history_count": 'عدد الدروس المقروءة',
        "profile_no_data": 'لا تتوفر بيانات لهذا الحقل.',
        "welcome": "مرحباً بك في مكتبتك الجامعية",
        "login": "تسجيل الدخول",
        "register": "إنشاء حساب جديد",
        "email": "البريد الإلكتروني",
        "password": "كلمة المرور",
        "first_name": "الاسم",
        "last_name": "اللقب",
        "university_number": "رقم التسجيل الجامعي",
        "preview": "معاينة الواجهة",
        "home": "الرئيسية",
        "subjects": "المقاييس الدراسية",
        "settings": "الإعدادات",
        "language": "لغة التطبيق",
        "theme": "مظهر التطبيق",
        "light": "الوضع الفاتح",
        "dark": "الوضع الداكن",
        "back": "رجوع",
        "logout": "تسجيل الخروج",
        "coming_soon": "سيتم رفع دروس قريباً",
        "subject_files": "الدروس والملفات",
        "search_files": "ابحث عن درس أو ملف...",
        "no_search_results": "لا توجد ملفات تطابق بحثك.",
        "refresh_files": "تحديث الملفات",
        "favorites": "المفضلة",
        "add_favorite": "إضافة إلى المفضلة ⭐",
        "remove_favorite": "إزالة من المفضلة",
        "open_favorite_file": "فتح الدرس",
        "saved_favorite": "تمت إضافة الدرس إلى المفضلة.",
        "removed_favorite": "تمت إزالة الدرس من المفضلة.",
        "no_favorites": "لم تحفظ أي درس في المفضلة بعد.",
        "reading_history": "سجل القراءة",
        "no_history": "لم تفتح أي درس بعد.",
        "last_opened": "آخر فتح",
        "remove_history_item": "حذف من السجل",
        "clear_history": "مسح سجل القراءة",
        "history_cleared": "تم مسح سجل القراءة.",
        "favorite_subject": "المقياس",
        "sort_files": "ترتيب الملفات",
        "sort_name": "الاسم: أ-ي",
        "sort_newest": "الأحدث أولاً",
        "sort_oldest": "الأقدم أولاً",
        "date_unavailable": "تاريخ الرفع غير متوفر من الخادم؛ عُرضت الملفات بترتيبها الأصلي.",
        "login_notice": "سيتم ربط تسجيل الدخول بالخادم في المرحلة القادمة.",
        "register_notice": "سيتم ربط إنشاء الحساب بالخادم في المرحلة القادمة.",
        "fill_all": "يرجى ملء جميع الحقول.",
        "invalid_email": "يرجى إدخال بريد إلكتروني صحيح.",
        "password_rules": "كلمة المرور يجب أن تحتوي على 8 أحرف على الأقل، وحرف كبير وصغير ورقم ورمز.",
        "registration_success": "تم إنشاء الحساب بنجاح. حسابك الآن قيد مراجعة الإدارة.",
        "login_success": "تم تسجيل الدخول بنجاح.",
        "network_error": "تعذر الاتصال بالخادم. تأكد من تشغيل FastAPI واتصال الشبكة.",
        "preview_requires_login": "يرجى تسجيل الدخول بحساب موافق عليه للوصول إلى المكتبة.",
        "bad_credentials": "البريد الإلكتروني أو كلمة المرور غير صحيحة.",
        "pending_account": "حسابك قيد المراجعة. يرجى انتظار موافقة الإدارة.",
        "inactive_account": "هذا الحساب غير مفعل.",
        "duplicate_email": "البريد الإلكتروني مسجل مسبقاً.",
        "duplicate_number": "رقم التسجيل الجامعي مسجل مسبقاً.",
        "invalid_number": "رقم التسجيل يجب أن يتكون من 12 رقماً.",
        "choose_language": "اختر اللغة",
        "choose_theme": "اختر المظهر",
        "semester": "السنة الأولى ماستر - السداسي الأول",
        "preview_notice": "هذه معاينة للتصميم فقط",
        "subjects_count": "9 مقاييس دراسية",
        "notifications": "الإشعارات",
        "no_notifications": "لا توجد إشعارات حالياً.",
        "new_lessons_notice": "تم رفع دروس جديدة في المكتبة.",
        "new_lessons_count": "تم رفع {count} درس/دروس جديدة.",
        "mark_notifications_read": "تحديد الكل كمقروء",
        "about_app": "حول التطبيق",
        "about_title": "عن المكتبة الجامعية",
        "about_developer": "تطوير التطبيق",
        "about_developer_name": "زرقي محمد - طالب ماستر 1 قانون أعمال",
        "about_purpose": "وظيفة التطبيق",
        "about_purpose_text": "منصة تعليمية رقمية مخصصة لطلبة السنة الأولى ماستر في تخصص قانون الأعمال، تجمع الدروس والملفات الجامعية في مكان واحد وتسهّل الوصول إليها وتنظيمها.",
        "about_audience": "الفئة المستهدفة",
        "about_audience_text": "طلبة السنة الأولى ماستر - قانون الأعمال.",
        "about_features": "أهم الخدمات",
        "about_features_text": "تصفح المقاييس والدروس، فتح الملفات، حفظ المفضلة، سجل القراءة، الإشعارات، البحث وترتيب الملفات، وتخصيص اللغة والمظهر.",
        "about_version": "رقم الإصدار",
        "about_updated": "تاريخ الإصدار / آخر تحديث",
        "about_rights": "جميع الحقوق محفوظة.",
        "about_close": "إغلاق",
        "about_volunteer_title": "استبيان التطوع والمساهمة",
        "about_volunteer_text": "هل ترغب في التطوع أو اقتراح فكرة أو ميزة جديدة للمساهمة في تطوير التطبيق؟ يسعدنا التواصل معك والاستماع إلى أفكارك.",
        "about_volunteer_contact": "نعم، أريد التطوع أو تقديم فكرة - تواصل عبر واتساب",
        "contract": "عقود أعمال",
        "investment": "قانون الاستثمار",
        "consumer": "قانون حماية المستهلك",
        "stock": "بورصة القيم المنقولة",
        "methodology": "منهجية العلوم القانونية",
        "industrial": "الملكية الصناعية",
        "english": "اللغة الإنجليزية",
        "entrepreneurship": "المقاولاتية",
        "programming": "البرمجة",
    },

    "fr": {
        "app_name": "Bibliothèque universitaire",
        "profile": 'Profil',
        "profile_name": 'Nom complet',
        "profile_first_name": 'Prénom',
        "profile_last_name": 'Nom',
        "profile_university_number": 'Numéro universitaire',
        "profile_email": 'Adresse e-mail',
        "profile_status": 'État du compte',
        "profile_approved": 'Approuvé',
        "profile_pending": 'En attente',
        "profile_inactive": 'Inactif',
        "profile_unknown": 'Non précisé',
        "profile_favorites_count": 'Cours favoris',
        "profile_history_count": 'Cours consultés',
        "profile_no_data": 'Aucune donnée disponible.',
        "welcome": "Bienvenue dans votre bibliothèque",
        "login": "Connexion",
        "register": "Créer un compte",
        "email": "Adresse e-mail",
        "password": "Mot de passe",
        "first_name": "Prénom",
        "last_name": "Nom",
        "university_number": "Numéro universitaire",
        "preview": "Aperçu de l'application",
        "home": "Accueil",
        "subjects": "Matières",
        "settings": "Paramètres",
        "language": "Langue de l'application",
        "theme": "Apparence",
        "light": "Mode clair",
        "dark": "Mode sombre",
        "back": "Retour",
        "logout": "Déconnexion",
        "coming_soon": "Les cours seront bientôt disponibles",
        "subject_files": "Cours et fichiers",
        "search_files": "Rechercher un cours ou un fichier...",
        "no_search_results": "Aucun fichier ne correspond à votre recherche.",
        "refresh_files": "Actualiser les fichiers",
        "favorites": "Favoris",
        "add_favorite": "Ajouter aux favoris ⭐",
        "remove_favorite": "Retirer des favoris",
        "open_favorite_file": "Ouvrir le cours",
        "saved_favorite": "Le cours a été ajouté aux favoris.",
        "removed_favorite": "Le cours a été retiré des favoris.",
        "no_favorites": "Vous n’avez encore enregistré aucun cours.",
        "reading_history": "Historique de lecture",
        "no_history": "Vous n’avez encore ouvert aucun cours.",
        "last_opened": "Dernière ouverture",
        "remove_history_item": "Retirer de l’historique",
        "clear_history": "Effacer l’historique",
        "history_cleared": "L’historique de lecture a été effacé.",
        "favorite_subject": "Matière",
        "sort_files": "Trier les fichiers",
        "sort_name": "Nom : A-Z",
        "sort_newest": "Plus récents",
        "sort_oldest": "Plus anciens",
        "date_unavailable": "La date d’envoi n’est pas fournie par le serveur ; ordre d’origine conservé.",
        "login_notice": "La connexion au serveur sera ajoutée à l'étape suivante.",
        "register_notice": "L'inscription au serveur sera ajoutée à l'étape suivante.",
        "fill_all": "Veuillez remplir tous les champs.",
        "invalid_email": "Veuillez saisir une adresse e-mail valide.",
        "password_rules": "Le mot de passe doit contenir au moins 8 caractères, une majuscule, une minuscule, un chiffre et un symbole.",
        "registration_success": "Compte créé. Votre compte est en attente de validation par l'administration.",
        "login_success": "Connexion réussie.",
        "network_error": "Connexion au serveur impossible. Vérifiez que FastAPI fonctionne et que le réseau est disponible.",
        "preview_requires_login": "Connectez-vous avec un compte approuvé pour accéder à la bibliothèque.",
        "bad_credentials": "Adresse e-mail ou mot de passe incorrect.",
        "pending_account": "Votre compte est en attente de validation par l'administration.",
        "inactive_account": "Ce compte n'est pas activé.",
        "duplicate_email": "Cette adresse e-mail est déjà utilisée.",
        "duplicate_number": "Ce numéro universitaire est déjà utilisé.",
        "invalid_number": "Le numéro universitaire doit contenir 12 chiffres.",
        "choose_language": "Choisir la langue",
        "choose_theme": "Choisir le thème",
        "semester": "Master 1 - Premier semestre",
        "preview_notice": "Aperçu du design uniquement",
        "subjects_count": "9 matières",
        "notifications": "Notifications",
        "no_notifications": "Aucune notification pour le moment.",
        "new_lessons_notice": "De nouveaux cours ont été ajoutés à la bibliothèque.",
        "new_lessons_count": "{count} nouveau(x) cours ajouté(s).",
        "mark_notifications_read": "Tout marquer comme lu",
        "about_app": "À propos",
        "about_title": "À propos de la bibliothèque",
        "about_developer": "Développement",
        "about_developer_name": "Mohamed Zerki - Étudiant en Master 1, droit des affaires",
        "about_purpose": "Objectif de l'application",
        "about_purpose_text": "Une plateforme éducative numérique destinée aux étudiants de première année de Master en droit des affaires. Elle rassemble les cours et les documents universitaires et facilite leur consultation et leur organisation.",
        "about_audience": "Public concerné",
        "about_audience_text": "Master 1 - Droit des affaires.",
        "about_features": "Fonctionnalités principales",
        "about_features_text": "Consultation des matières et des cours, ouverture des fichiers, favoris, historique de lecture, notifications, recherche et tri, choix de la langue et du thème.",
        "about_version": "Version",
        "about_updated": "Date de version / dernière mise à jour",
        "about_rights": "Tous droits réservés.",
        "about_close": "Fermer",
        "about_volunteer_title": "Questionnaire de bénévolat et de contribution",
        "about_volunteer_text": "Souhaitez-vous contribuer bénévolement ou proposer une idée ou une nouvelle fonctionnalité pour améliorer l’application ? Contactez le développeur pour partager vos idées.",
        "about_volunteer_contact": "Oui, je souhaite contribuer - Contacter sur WhatsApp",
        "contract": "Contrats d'affaires",
        "investment": "Droit de l'investissement",
        "consumer": "Droit de la consommation",
        "stock": "Bourse des valeurs mobilières",
        "methodology": "Méthodologie juridique",
        "industrial": "Propriété industrielle",
        "english": "Langue anglaise",
        "entrepreneurship": "Entrepreneuriat",
        "programming": "Programmation",
    },

    "en": {
        "app_name": "University Library",
        "profile": 'Profile',
        "profile_name": 'Full name',
        "profile_first_name": 'First name',
        "profile_last_name": 'Last name',
        "profile_university_number": 'University number',
        "profile_email": 'Email address',
        "profile_status": 'Account status',
        "profile_approved": 'Approved',
        "profile_pending": 'Pending review',
        "profile_inactive": 'Inactive',
        "profile_unknown": 'Not specified',
        "profile_favorites_count": 'Favorite lessons',
        "profile_history_count": 'Lessons read',
        "profile_no_data": 'No data available.',
        "welcome": "Welcome to your university library",
        "login": "Sign in",
        "register": "Create an account",
        "email": "Email address",
        "password": "Password",
        "first_name": "First name",
        "last_name": "Last name",
        "university_number": "University number",
        "preview": "Preview application",
        "home": "Home",
        "subjects": "Study subjects",
        "settings": "Settings",
        "language": "Application language",
        "theme": "Appearance",
        "light": "Light mode",
        "dark": "Dark mode",
        "back": "Back",
        "logout": "Log out",
        "coming_soon": "Lessons will be uploaded soon",
        "subject_files": "Lessons and files",
        "search_files": "Search lessons or files...",
        "no_search_results": "No files match your search.",
        "refresh_files": "Refresh files",
        "favorites": "Favorites",
        "add_favorite": "Add to favorites ⭐",
        "remove_favorite": "Remove from favorites",
        "open_favorite_file": "Open lesson",
        "saved_favorite": "Lesson added to favorites.",
        "removed_favorite": "Lesson removed from favorites.",
        "no_favorites": "You have not saved any lessons yet.",
        "reading_history": "Reading history",
        "no_history": "You have not opened any lessons yet.",
        "last_opened": "Last opened",
        "remove_history_item": "Remove from history",
        "clear_history": "Clear reading history",
        "history_cleared": "Reading history has been cleared.",
        "favorite_subject": "Subject",
        "sort_files": "Sort files",
        "sort_name": "Name: A-Z",
        "sort_newest": "Newest first",
        "sort_oldest": "Oldest first",
        "date_unavailable": "Upload dates are not provided by the server; original order is kept.",
        "login_notice": "Server login will be connected in the next stage.",
        "register_notice": "Server registration will be connected in the next stage.",
        "fill_all": "Please complete all fields.",
        "invalid_email": "Please enter a valid email address.",
        "password_rules": "Password must be at least 8 characters and include uppercase, lowercase, a number, and a symbol.",
        "registration_success": "Account created. It is now waiting for administrator approval.",
        "login_success": "Login successful.",
        "network_error": "Could not connect to the server. Check that FastAPI is running and the network is available.",
        "preview_requires_login": "Please sign in with an approved account to access the library.",
        "bad_credentials": "Email or password is incorrect.",
        "pending_account": "Your account is waiting for administrator approval.",
        "inactive_account": "This account is not active.",
        "duplicate_email": "This email address is already registered.",
        "duplicate_number": "This university number is already registered.",
        "invalid_number": "University number must contain exactly 12 digits.",
        "choose_language": "Choose language",
        "choose_theme": "Choose appearance",
        "semester": "First-year Master's - First semester",
        "preview_notice": "Design preview only",
        "subjects_count": "9 study subjects",
        "notifications": "Notifications",
        "no_notifications": "There are no notifications yet.",
        "new_lessons_notice": "New lessons have been added to the library.",
        "new_lessons_count": "{count} new lesson(s) added.",
        "mark_notifications_read": "Mark all as read",
        "about_app": "About the app",
        "about_title": "About the University Library",
        "about_developer": "Developer",
        "about_developer_name": "Mohamed Zerki - Master 1 Business Law student",
        "about_purpose": "Application purpose",
        "about_purpose_text": "A digital learning platform designed for first-year Master's students in Business Law. It brings university lessons and study files together and makes them easier to access and organize.",
        "about_audience": "Intended users",
        "about_audience_text": "First-year Master's - Business Law.",
        "about_features": "Main features",
        "about_features_text": "Browse subjects and lessons, open files, save favorites, reading history, notifications, search and sorting, and language and appearance settings.",
        "about_version": "Version",
        "about_updated": "Version date / Last updated",
        "about_rights": "All rights reserved.",
        "about_close": "Close",
        "about_volunteer_title": "Volunteering and contribution survey",
        "about_volunteer_text": "Would you like to volunteer or suggest an idea or a new feature to help improve the app? Contact the developer to share your ideas.",
        "about_volunteer_contact": "Yes, I would like to contribute - Contact on WhatsApp",
        "contract": "Business Contracts",
        "investment": "Investment Law",
        "consumer": "Consumer Protection Law",
        "stock": "Securities Exchange",
        "methodology": "Legal Research Methodology",
        "industrial": "Industrial Property",
        "english": "English Language",
        "entrepreneurship": "Entrepreneurship",
        "programming": "Programming",
    }
}


# ==========================================
# المقاييس التسعة
# ==========================================

SUBJECTS = [
    # رموز نصية بسيطة لضمان ظهورها على مختلف الخطوط والأجهزة.
    ("contract", "01"),
    ("investment", "02"),
    ("consumer", "03"),
    ("stock", "04"),
    ("methodology", "05"),
    ("industrial", "06"),
    ("english", "EN"),
    ("entrepreneurship", "08"),
    ("programming", "09"),
]


# ==========================================
# أدوات مساعدة
# ==========================================

def translated(text, lang):
    """إرجاع النص المترجم مع تشكيل العربية وضبط اتجاه RTL عند الحاجة."""
    if text is None:
        return ""

    text = str(TRANSLATIONS.get(lang, {}).get(text, text))

    # لا نعيد تشكيل الفرنسية أو الإنجليزية حتى لا ينعكس ترتيب حروفهما.
    if lang == "ar" and any("\u0600" <= char <= "\u06ff" for char in text):
        try:
            return get_display(arabic_reshaper.reshape(text))
        except Exception:
            return text

    return text


def make_label(
    text,
    lang,
    font_size=16,
    color=(0, 0, 0, 1),
    bold=False,
    halign="center",
    **kwargs
):
    font = ARABIC_FONT if lang == "ar" else LATIN_FONT

    label = Label(
        text=translated(text, lang),
        font_name=font,
        font_size=sp(font_size),
        color=color,
        bold=bold,
        halign=halign,
        valign="middle",
        **kwargs
    )

    label.bind(
        size=lambda instance, value: setattr(instance, "text_size", value)
    )

    return label


def make_button(text, lang, bg, fg, callback, height=48):
    font = ARABIC_FONT if lang == "ar" else LATIN_FONT

    button = Button(
        text=translated(text, lang),
        font_name=font,
        font_size=sp(15),
        color=fg,
        background_normal="",
        background_down="",
        background_color=bg,
        size_hint_y=None,
        height=dp(height)
    )

    button.bind(on_release=callback)

    return button


class ArabicNameInput(TextInput):
    """
    يحتفظ بالنص العربي الأصلي في خاصية text،
    ويعرض نسخة مشكلة بصرياً حتى لا تظهر الحروف منفصلة.
    """

    def __init__(self, **kwargs):
        self._display_font = kwargs.get("font_name", ARABIC_FONT)
        self._display_text_color = kwargs.get(
            "foreground_color", (0, 0, 0, 1)
        )
        self._display_hint_color = kwargs.get(
            "hint_text_color", (0.5, 0.5, 0.5, 1)
        )

        super().__init__(**kwargs)

        # إخفاء النص الخام بصرياً فقط مع الاحتفاظ به في self.text.
        self.foreground_color = (0, 0, 0, 0)
        self.hint_text_color = (0, 0, 0, 0)

        self.display_label = Label(
            text="",
            font_name=self._display_font,
            font_size=self.font_size,
            color=self._display_text_color,
            halign="right",
            valign="middle",
            shorten=True,
            shorten_from="left"
        )
        self.add_widget(self.display_label)

        self.bind(
            text=self.update_arabic_display,
            hint_text=self.update_arabic_display,
            pos=self.update_arabic_display,
            size=self.update_arabic_display,
            padding=self.update_arabic_display,
            font_size=self.update_arabic_display,
            foreground_color=self.update_arabic_display,
            hint_text_color=self.update_arabic_display
        )

        self.update_arabic_display()

    def update_arabic_display(self, *args):
        value = self.text if self.text else self.hint_text

        if value:
            try:
                display_value = get_display(arabic_reshaper.reshape(value))
            except Exception:
                display_value = value
        else:
            display_value = ""

        self.display_label.text = display_value
        self.display_label.font_size = self.font_size
        self.display_label.font_name = self.font_name
        self.display_label.color = (
            self._display_text_color if self.text else self._display_hint_color
        )

        padding = self.padding
        if isinstance(padding, (int, float)):
            left = right = top = bottom = padding
        elif len(padding) == 2:
            left = right = padding[0]
            top = bottom = padding[1]
        else:
            left, top, right, bottom = padding

        self.display_label.pos = (self.x + left, self.y + bottom)
        self.display_label.size = (
            max(0, self.width - left - right),
            max(0, self.height - top - bottom)
        )
        self.display_label.text_size = self.display_label.size


# ==========================================
# البطاقة ذات الزوايا المستديرة
# ==========================================

class Panel(BoxLayout):

    def __init__(self, bg_color, **kwargs):
        super().__init__(**kwargs)

        with self.canvas.before:
            self.bg_instruction = Color(*bg_color)
            self.bg_rectangle = RoundedRectangle(
                pos=self.pos,
                size=self.size,
                radius=[dp(18)]
            )

        self.bind(pos=self.update_canvas, size=self.update_canvas)

    def update_canvas(self, *args):
        self.bg_rectangle.pos = self.pos
        self.bg_rectangle.size = self.size


def make_bottom_navigation(app, active="home"):
    """إنشاء شريط التنقل السفلي للشاشات الرئيسية."""
    lang = app.lang
    palette = app.palette

    labels = {
        "ar": {
            "home": "الرئيسية", "subjects": "المقاييس",
            "favorites": "المفضلة", "notifications": "الإشعارات",
            "profile": "حسابي"
        },
        "fr": {
            "home": "Accueil", "subjects": "Matières",
            "favorites": "Favoris", "notifications": "Alertes",
            "profile": "Profil"
        },
        "en": {
            "home": "Home", "subjects": "Subjects",
            "favorites": "Saved", "notifications": "Alerts",
            "profile": "Profile"
        }
    }
    # أحرف لاتينية قصيرة بدلاً من Emoji/رموز قد تظهر كمربعات على بعض الخطوط.
    icons = {
        "home": "H", "subjects": "M", "favorites": "F",
        "notifications": "!", "profile": "P"
    }
    targets = ("home", "subjects", "favorites", "notifications", "profile")
    words = labels.get(lang, labels["ar"])

    bar = BoxLayout(
        orientation="horizontal",
        size_hint_y=None,
        height=dp(66),
        spacing=dp(3),
        padding=[dp(4), dp(5), dp(4), dp(3)]
    )
    with bar.canvas.before:
        Color(*palette["card"])
        bar._background = RoundedRectangle(
            pos=bar.pos, size=bar.size, radius=[dp(15)]
        )
    def update_background(*_):
        bar._background.pos = bar.pos
        bar._background.size = bar.size
    bar.bind(pos=update_background, size=update_background)

    for key in targets:
        selected = (active == key)
        button_text = words[key]
        if key == "notifications":
            unread = app.get_unread_notifications_count()
            if unread:
                button_text = f"{button_text} ({unread})"

        button = Button(
            text=f"{icons[key]}\n{translated(button_text, lang)}",
            font_name=ARABIC_FONT if lang == "ar" else LATIN_FONT,
            font_size=sp(10 if lang == "ar" else 9),
            bold=selected,
            color=palette["primary"] if selected else palette["muted"],
            background_normal="",
            background_down="",
            background_color=(palette["secondary"] if selected
                              else (0, 0, 0, 0)),
            size_hint=(1, 1),
            halign="center",
            valign="middle"
        )
        button.bind(
            size=lambda instance, value: setattr(
                instance, "text_size", (value[0] - dp(2), value[1] - dp(2))
            )
        )
        if key == "notifications":
            button.bind(on_release=lambda *_: app.show_notifications())
        else:
            button.bind(on_release=lambda *_args, target=key: app.go(target))
        bar.add_widget(button)

    return bar


# ==========================================
# الشاشة الأساسية
# ==========================================

class BaseScreen(Screen):

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.app = App.get_running_app()

        with self.canvas.before:
            self.bg_color_instruction = Color(*self.app.palette["background"])
            self.bg_rectangle = Rectangle(pos=self.pos, size=self.size)

        self.bind(pos=self.update_background, size=self.update_background)

    def update_background(self, *args):
        self.bg_rectangle.pos = self.pos
        self.bg_rectangle.size = self.size

    def refresh(self):
        self.bg_color_instruction.rgba = self.app.palette["background"]
        self.update_background()


# ==========================================
# شاشة تسجيل الدخول
# ==========================================

class LoginScreen(BaseScreen):

    def refresh(self):
        super().refresh()
        self.clear_widgets()

        app = self.app
        p = app.palette
        lang = app.lang

        root = BoxLayout(
            orientation="vertical",
            padding=[dp(25), dp(28), dp(25), dp(20)],
            spacing=dp(12)
        )

        root.add_widget(Widget(size_hint_y=0.4))

        logo = Panel(
            p["primary"],
            orientation="vertical",
            size_hint=(None, None),
            size=(dp(80), dp(80)),
            pos_hint={"center_x": 0.5}
        )

        logo.add_widget(make_label("UL", lang, 26, p["white"], True))
        root.add_widget(logo)

        root.add_widget(
            make_label(
                "app_name", lang, 24, p["text"], True,
                size_hint_y=None, height=dp(50)
            )
        )

        root.add_widget(
            make_label(
                "welcome", lang, 14, p["muted"],
                size_hint_y=None, height=dp(32)
            )
        )

        form = Panel(
            p["card"],
            orientation="vertical",
            padding=dp(18),
            spacing=dp(11),
            size_hint_y=None,
            height=dp(212)
        )

        font = ARABIC_FONT if lang == "ar" else LATIN_FONT

        self.email_input = TextInput(
            hint_text=translated("email", lang),
            multiline=False,
            font_name=font,
            font_size=sp(15),
            size_hint_y=None,
            height=dp(48),
            background_normal="",
            background_active="",
            background_color=p["input"],
            foreground_color=p["text"],
            cursor_color=p["primary"],
            padding=[dp(12), dp(12)]
        )

        self.password_input = TextInput(
            hint_text=translated("password", lang),
            multiline=False,
            password=True,
            font_name=font,
            font_size=sp(15),
            size_hint_y=None,
            height=dp(48),
            background_normal="",
            background_active="",
            background_color=p["input"],
            foreground_color=p["text"],
            cursor_color=p["primary"],
            padding=[dp(12), dp(12)]
        )

        form.add_widget(self.email_input)
        form.add_widget(self.password_input)
        form.add_widget(
            make_button("login", lang, p["primary"], p["white"], self.login_action)
        )

        root.add_widget(form)

        root.add_widget(
            make_button(
                "register", lang, p["secondary"], p["text"],
                lambda *_: app.go("register")
            )
        )

        root.add_widget(
            make_button(
                "preview", lang, p["accent"], p["white"],
                lambda *_: app.show_message("preview_requires_login")
            )
        )

        root.add_widget(
            make_button(
                "settings", lang, p["background"], p["primary"],
                lambda *_: app.go("settings")
            )
        )

        root.add_widget(Widget(size_hint_y=0.4))

        root.add_widget(
            make_label(
                "preview_notice", lang, 11, p["muted"],
                size_hint_y=None, height=dp(22)
            )
        )

        self.add_widget(root)

    def login_action(self, *_):
        email = self.email_input.text.strip()
        password = self.password_input.text

        if not email or not password:
            self.app.show_message("fill_all")
            return

        if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            self.app.show_message("invalid_email")
            return

        self.app.api_request_async(
            "POST",
            "/login",
            {"email": email, "password": password},
            self.login_succeeded,
            self.login_failed
        )

    def login_succeeded(self, result):
        token = result.get("access_token") if isinstance(result, dict) else None
        student = result.get("student") if isinstance(result, dict) else None

        if not token or not isinstance(student, dict):
            self.app.show_message_text(
                "تعذر استلام بيانات الجلسة من الخادم."
            )
            return

        # حفظ رمز الجلسة محلياً وإتاحته لطلبات HTTP التالية
        self.app.access_token = token
        self.app.session_store.put("access_token", value=token)
        self.app.current_student = student

        self.email_input.text = ""
        self.password_input.text = ""

        self.app.go("home")
        self.app.start_notification_monitor()
        self.app.show_message("login_success")

    def login_failed(self, message):
        self.app.show_api_error(message)


# ==========================================
# شاشة إنشاء حساب
# ==========================================

class RegisterScreen(BaseScreen):

    def refresh(self):
        super().refresh()
        self.clear_widgets()

        app = self.app
        p = app.palette
        lang = app.lang

        outer = BoxLayout(orientation="vertical")

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        outer.add_widget(scroll)

        root = BoxLayout(
            orientation="vertical",
            padding=dp(25),
            spacing=dp(15),
            size_hint_y=None
        )
        root.bind(minimum_height=root.setter("height"))

        root.add_widget(
            make_label(
                "register", lang, 25, p["text"], True,
                size_hint_y=None, height=dp(65)
            )
        )

        fields = [
            "first_name",
            "last_name",
            "university_number",
            "email",
            "password"
        ]

        self.inputs = []

        font = ARABIC_FONT if lang == "ar" else LATIN_FONT

        for field in fields:
            # معالجة الاسم واللقب عند اختيار اللغة العربية فقط.
            input_class = (
                ArabicNameInput
                if lang == "ar" and field in ("first_name", "last_name")
                else TextInput
            )

            inp = input_class(
                hint_text=translated(field, lang),
                multiline=False,
                password=(field == "password"),
                font_name=font,
                font_size=sp(15),
                size_hint_y=None,
                height=dp(50),
                background_normal="",
                background_active="",
                background_color=p["input"],
                foreground_color=p["text"],
                cursor_color=p["primary"],
                padding=[dp(12), dp(12)]
            )

            self.inputs.append(inp)
            root.add_widget(inp)

        root.add_widget(
            make_button(
                "register", lang, p["primary"], p["white"],
                self.register_action
            )
        )

        root.add_widget(
            make_button(
                "back", lang, p["secondary"], p["text"],
                lambda *_: app.go("login")
            )
        )

        scroll.add_widget(root)
        self.add_widget(outer)

    def register_action(self, *_):
        if len(self.inputs) != 5:
            self.app.show_message("fill_all")
            return

        first_name, last_name, university_number, email = [
            field.text.strip() for field in self.inputs[:4]
        ]
        password = self.inputs[4].text

        if not all([first_name, last_name, university_number, email, password]):
            self.app.show_message("fill_all")
            return

        if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
            self.app.show_message("invalid_email")
            return

        if len(university_number) != 12 or not university_number.isdigit():
            self.app.show_message("invalid_number")
            return

        if not (
            len(password) >= 8
            and re.search(r"[A-Z]", password)
            and re.search(r"[a-z]", password)
            and re.search(r"\d", password)
            and re.search(r"[^A-Za-z0-9]", password)
        ):
            self.app.show_message("password_rules")
            return

        payload = {
            "first_name": first_name,
            "last_name": last_name,
            "university_number": university_number,
            "email": email,
            "password": password
        }

        self.app.api_request_async(
            "POST",
            "/register",
            payload,
            self.registration_succeeded,
            self.registration_failed
        )

    def registration_succeeded(self, student):
        for field in self.inputs:
            field.text = ""
        self.app.go("login")
        self.app.show_message("registration_success")

    def registration_failed(self, message):
        self.app.show_api_error(message)


# ==========================================
# الصفحة الرئيسية
# ==========================================

class HomeScreen(BaseScreen):

    def refresh(self):
        super().refresh()
        self.clear_widgets()

        app = self.app
        p = app.palette
        lang = app.lang

        root = BoxLayout(
            orientation="vertical",
            padding=[dp(18), dp(18), dp(18), dp(12)],
            spacing=dp(12)
        )

        header = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(55),
            spacing=dp(8)
        )

        header.add_widget(
            make_label(
                "app_name", lang, 20, p["text"], True, halign="left"
            )
        )

        header.add_widget(
            make_button(
                "favorites", lang, p["accent"], p["white"],
                lambda *_: app.go("favorites"), height=42
            )
        )

        about_button = Button(
            text="i",
            font_name=LATIN_FONT,
            font_size=sp(20),
            bold=True,
            color=p["text"],
            background_normal="",
            background_down="",
            background_color=p["secondary"],
            size_hint=(None, None),
            size=(dp(42), dp(42))
        )
        about_button.bind(on_release=lambda *_: app.show_about_app())
        header.add_widget(about_button)

        header.add_widget(
            make_button(
                "settings", lang, p["secondary"], p["text"],
                lambda *_: app.go("settings"), height=42
            )
        )

        root.add_widget(header)

        unread_count = app.get_unread_notifications_count()
        notification_text = TRANSLATIONS.get(lang, {}).get(
            "notifications", "Notifications"
        )
        if unread_count:
            notification_text += f"  ({unread_count})"

        notification_button = Button(
            text=("!  " + translated(notification_text, lang)),
            font_name=ARABIC_FONT if lang == "ar" else LATIN_FONT,
            font_size=sp(14),
            bold=True,
            color=p["text"],
            background_normal="",
            background_down="",
            background_color=p["secondary"],
            size_hint_y=None,
            height=dp(42)
        )
        notification_button.bind(
            on_release=lambda *_: app.show_notifications()
        )
        root.add_widget(notification_button)

        root.add_widget(
            make_button(
                "reading_history", lang, p["secondary"], p["text"],
                lambda *_: app.go("history"), height=40
            )
        )

        root.add_widget(
            make_button(
                "profile", lang, p["secondary"], p["text"],
                lambda *_: app.go("profile"), height=40
            )
        )

        welcome_panel = Panel(
            p["primary"],
            orientation="vertical",
            padding=dp(18),
            spacing=dp(7),
            size_hint_y=None,
            height=dp(125)
        )

        welcome_panel.add_widget(
            make_label("welcome", lang, 18, p["white"], True)
        )
        welcome_panel.add_widget(
            make_label("semester", lang, 13, p["white"])
        )

        root.add_widget(welcome_panel)

        root.add_widget(
            make_label(
                "subjects", lang, 19, p["text"], True,
                size_hint_y=None, height=dp(35)
            )
        )

        root.add_widget(
            make_label(
                "subjects_count", lang, 12, p["muted"],
                size_hint_y=None, height=dp(22)
            )
        )

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))

        grid = GridLayout(
            cols=2,
            spacing=dp(12),
            padding=[0, dp(5), 0, dp(10)],
            size_hint_y=None
        )

        grid.bind(minimum_height=grid.setter("height"))

        for subject_key, symbol in SUBJECTS:

            card = Button(
                text=(
                    symbol + "\n\n" + translated(subject_key, lang)
                ),
                font_name=(ARABIC_FONT if lang == "ar" else LATIN_FONT),
                font_size=sp(16),
                bold=True,
                color=p["text"],
                background_normal="",
                background_down="",
                background_color=p["card"],
                size_hint_y=None,
                height=dp(125),
                halign="center",
                valign="middle"
            )

            card.bind(
                size=lambda instance, value: setattr(
                    instance, "text_size",
                    (value[0] - dp(12), value[1] - dp(12))
                )
            )

            card.bind(
                on_release=lambda instance, key=subject_key:
                app.open_subject(key)
            )

            grid.add_widget(card)

        scroll.add_widget(grid)
        root.add_widget(scroll)

        root.add_widget(
            make_button(
                "logout", lang, p["secondary"], p["text"],
                lambda *_: app.logout()
            )
        )

        root.add_widget(make_bottom_navigation(app, "home"))
        self.add_widget(root)


class SubjectsScreen(BaseScreen):
    """صفحة مستقلة تعرض مقاييس السنة الأولى ماستر."""

    def refresh(self):
        super().refresh()
        self.clear_widgets()
        app = self.app
        p = app.palette
        lang = app.lang

        root = BoxLayout(
            orientation="vertical", padding=dp(18), spacing=dp(12)
        )
        header = BoxLayout(
            orientation="horizontal", size_hint_y=None,
            height=dp(48), spacing=dp(8)
        )
        header.add_widget(make_label(
            "subjects", lang, 21, p["text"], True, halign="right"
        ))
        root.add_widget(header)
        root.add_widget(make_label(
            "subjects_count", lang, 12, p["muted"],
            size_hint_y=None, height=dp(24)
        ))

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        grid = GridLayout(
            cols=2, spacing=dp(12), padding=[0, dp(5), 0, dp(10)],
            size_hint_y=None
        )
        grid.bind(minimum_height=grid.setter("height"))

        for subject_key, symbol in SUBJECTS:
            card = Button(
                text=symbol + "\n\n" + translated(subject_key, lang),
                font_name=ARABIC_FONT if lang == "ar" else LATIN_FONT,
                font_size=sp(15), bold=True, color=p["text"],
                background_normal="", background_down="",
                background_color=p["card"], size_hint_y=None,
                height=dp(125), halign="center", valign="middle"
            )
            card.bind(size=lambda instance, value: setattr(
                instance, "text_size",
                (value[0] - dp(12), value[1] - dp(12))
            ))
            card.bind(
                on_release=lambda instance, key=subject_key: app.open_subject(key)
            )
            grid.add_widget(card)

        scroll.add_widget(grid)
        root.add_widget(scroll)
        root.add_widget(make_bottom_navigation(app, "subjects"))
        self.add_widget(root)


# ==========================================
# شاشة المقاييس
# ==========================================

class SubjectScreen(BaseScreen):

    def refresh(self):
        super().refresh()
        self.clear_widgets()
        self.all_files = []
        self.sort_mode = "name"

        app = self.app
        p = app.palette
        lang = app.lang

        root = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(10)
        )

        header = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(46),
            spacing=dp(8)
        )
        header.add_widget(
            make_button(
                "back", lang, p["secondary"], p["text"],
                lambda *_: app.go("home"), height=42
            )
        )
        header.add_widget(
            make_button(
                "refresh_files", lang, p["primary"], p["white"],
                self.reload_files, height=42
            )
        )
        root.add_widget(header)

        root.add_widget(
            make_label(
                app.selected_subject, lang, 23, p["text"], True,
                size_hint_y=None, height=dp(58)
            )
        )

        root.add_widget(
            make_label(
                "subject_files", lang, 17, p["muted"], True,
                size_hint_y=None, height=dp(32)
            )
        )

        self.search_input = TextInput(
            hint_text=translated("search_files", lang),
            multiline=False,
            font_name=ARABIC_FONT if lang == "ar" else LATIN_FONT,
            font_size=sp(14),
            size_hint_y=None,
            height=dp(46),
            background_normal="",
            background_active="",
            background_color=p["input"],
            foreground_color=p["text"],
            cursor_color=p["primary"],
            padding=[dp(12), dp(11)]
        )
        self.search_input.bind(text=self.filter_files)
        root.add_widget(self.search_input)

        sort_row = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(44),
            spacing=dp(8)
        )
        sort_row.add_widget(
            make_label(
                "sort_files", lang, 13, p["muted"], True,
                size_hint_x=0.34
            )
        )

        sort_values = [
            translated("sort_name", lang),
            translated("sort_newest", lang),
            translated("sort_oldest", lang)
        ]
        self.sort_spinner = Spinner(
            text=translated("sort_name", lang),
            values=sort_values,
            size_hint=(0.66, 1),
            font_name=ARABIC_FONT if lang == "ar" else LATIN_FONT,
            font_size=sp(13),
            background_normal="",
            background_color=p["secondary"],
            color=p["text"]
        )
        self.sort_spinner.bind(text=self.change_sort)
        sort_row.add_widget(self.sort_spinner)
        root.add_widget(sort_row)

        self.sort_info_label = make_label(
            "", lang, 10, p["muted"],
            size_hint_y=None, height=dp(18)
        )
        root.add_widget(self.sort_info_label)

        self.files_container = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
            size_hint_y=None,
            padding=[0, dp(5)]
        )
        self.files_container.bind(
            minimum_height=self.files_container.setter("height")
        )

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        scroll.add_widget(self.files_container)
        root.add_widget(scroll)

        root.add_widget(make_bottom_navigation(app, "subjects"))
        self.add_widget(root)
        self.reload_files()

    def reload_files(self, *_):
        self.all_files = []
        if hasattr(self, "sort_info_label"):
            self.sort_info_label.text = ""
        self.show_status("جار تحميل الدروس...")
        self.app.load_subject_files(
            self.app.selected_subject,
            self.display_files,
            self.display_error
        )

    def show_status(self, message):
        self.files_container.clear_widgets()
        self.files_container.add_widget(
            make_label(
                message, self.app.lang, 16, self.app.palette["muted"],
                size_hint_y=None, height=dp(90)
            )
        )

    def display_files(self, result):
        files = result.get("files", []) if isinstance(result, dict) else []
        self.all_files = [item for item in files if isinstance(item, dict)]

        if not self.all_files:
            message = (
                result.get("message") if isinstance(result, dict) else None
            ) or "coming_soon"
            self.show_status(message)
            return

        self.filter_files()

    def change_sort(self, _spinner, selected_text):
        lang = self.app.lang
        if selected_text == translated("sort_newest", lang):
            self.sort_mode = "newest"
        elif selected_text == translated("sort_oldest", lang):
            self.sort_mode = "oldest"
        else:
            self.sort_mode = "name"
        self.filter_files()

    @staticmethod
    def _file_date_timestamp(item):
        """Read common upload-date field names without assuming one API schema."""
        date_fields = (
            "uploaded_at", "created_at", "upload_date",
            "created_on", "date_uploaded", "date"
        )
        value = None
        for field in date_fields:
            if item.get(field) not in (None, ""):
                value = item.get(field)
                break

        if value is None:
            return None

        try:
            if isinstance(value, (int, float)):
                number = float(value)
                # Accept seconds or milliseconds since Unix epoch.
                return number / 1000.0 if number > 100000000000 else number

            text_value = str(value).strip()
            if text_value.endswith("Z"):
                text_value = text_value[:-1] + "+00:00"
            parsed = datetime.fromisoformat(text_value)
            return parsed.timestamp()
        except (TypeError, ValueError, OverflowError, OSError):
            return None

    def _sort_files(self, files):
        if self.sort_mode == "name":
            return sorted(
                files,
                key=lambda item: str(
                    item.get("title") or item.get("filename") or ""
                ).casefold()
            )

        dated = []
        undated = []
        for original_index, item in enumerate(files):
            timestamp = self._file_date_timestamp(item)
            if timestamp is None:
                undated.append((original_index, item))
            else:
                dated.append((timestamp, original_index, item))

        if not dated:
            if hasattr(self, "sort_info_label"):
                self.sort_info_label.text = translated(
                    "date_unavailable", self.app.lang
                )
            return list(files)

        if hasattr(self, "sort_info_label"):
            self.sort_info_label.text = ""

        dated.sort(
            key=lambda entry: (entry[0], entry[1]),
            reverse=(self.sort_mode == "newest")
        )
        # Keep entries without a date at the end in their original order.
        return [entry[2] for entry in dated] + [
            entry[1] for entry in undated
        ]

    def filter_files(self, *_):
        if not hasattr(self, "files_container"):
            return

        query = ""
        if getattr(self, "search_input", None):
            query = self.search_input.text.strip().casefold()

        if query:
            filtered = []
            for item in self.all_files:
                if not isinstance(item, dict):
                    continue
                searchable = " ".join(
                    str(item.get(key) or "") for key in (
                        "title", "filename", "description"
                    )
                ).casefold()
                if query in searchable:
                    filtered.append(item)
        else:
            filtered = list(self.all_files)

        filtered = self._sort_files(filtered)
        self.render_file_cards(filtered)

    def render_file_cards(self, files):
        self.files_container.clear_widgets()

        if not files:
            self.show_status("no_search_results")
            return

        p = self.app.palette
        lang = self.app.lang

        def format_file_size(size):
            if size is None:
                return (
                    "غير متوفر" if lang == "ar"
                    else "Indisponible" if lang == "fr"
                    else "Unavailable"
                )

            try:
                size = float(size)

                if size < 0:
                    raise ValueError

                if size < 1024:
                    return f"{size:.0f} B"
                elif size < 1024 * 1024:
                    return f"{size / 1024:.1f} KB"
                elif size < 1024 * 1024 * 1024:
                    return f"{size / (1024 * 1024):.2f} MB"
                else:
                    return f"{size / (1024 * 1024 * 1024):.2f} GB"

            except (ValueError, TypeError):
                return (
                    "غير متوفر" if lang == "ar"
                    else "Indisponible" if lang == "fr"
                    else "Unavailable"
                )

        def format_upload_date(value):
            if not value:
                return (
                    "غير محدد" if lang == "ar"
                    else "Non définie" if lang == "fr"
                    else "Not specified"
                )

            try:
                date_value = datetime.fromisoformat(
                    str(value).replace("Z", "+00:00")
                )

                return date_value.strftime("%Y-%m-%d")

            except (ValueError, TypeError):
                return str(value)[:10]

        for item in files:

            filename = item.get("filename") or ""
            title = item.get("title") or filename or "ملف دراسي"
            description = item.get("description") or ""
            file_url = item.get("file_url") or ""

            # تحديد نوع الملف
            extension = os.path.splitext(
                urlparse(filename).path
            )[1].replace(".", "").upper()

            if not extension and file_url:
                extension = os.path.splitext(
                    urlparse(file_url).path
                )[1].replace(".", "").upper()

            if not extension:
                extension = "FILE"

            is_pdf = extension == "PDF"

            # معلومات حجم الملف وتاريخ الرفع
            file_size = format_file_size(item.get("size_bytes"))
            upload_date = format_upload_date(item.get("created_at"))

            if lang == "ar":
                metadata_text = (
                    f"الحجم: {file_size}  |  تاريخ الرفع: {upload_date}"
                )
            elif lang == "fr":
                metadata_text = (
                    f"Taille : {file_size}  |  Date : {upload_date}"
                )
            else:
                metadata_text = (
                    f"Size: {file_size}  |  Uploaded: {upload_date}"
                )

            # حساب ارتفاع البطاقة حسب العناصر الموجودة
            child_heights = [48, 40, 40, 40]

            if description:
                child_heights.append(34)

            if filename:
                child_heights.append(20)

            child_heights.append(24)

            card_height = (
                26
                + sum(child_heights)
                + (len(child_heights) - 1) * 8
            )

            file_panel = Panel(
                p["card"],
                orientation="vertical",
                padding=dp(13),
                spacing=dp(8),
                size_hint_y=None,
                height=dp(card_height)
            )

            # رأس البطاقة
            heading = BoxLayout(
                orientation="horizontal",
                spacing=dp(10),
                size_hint_y=None,
                height=dp(48)
            )

            file_type = Panel(
                p["primary"] if is_pdf else p["secondary"],
                orientation="vertical",
                size_hint=(None, 1),
                width=dp(58),
                padding=dp(3)
            )

            file_type.add_widget(
                make_label(
                    extension[:5],
                    lang,
                    12,
                    p["white"] if is_pdf else p["primary"],
                    True
                )
            )

            heading.add_widget(file_type)

            heading.add_widget(
                make_label(
                    title,
                    lang,
                    15,
                    p["text"],
                    True,
                    halign="right"
                )
            )

            file_panel.add_widget(heading)

            # وصف الدرس
            if description:
                file_panel.add_widget(
                    make_label(
                        description,
                        lang,
                        12,
                        p["muted"],
                        halign="right",
                        size_hint_y=None,
                        height=dp(34)
                    )
                )

            # اسم الملف الأصلي
            if filename:
                file_panel.add_widget(
                    make_label(
                        filename,
                        lang,
                        10,
                        p["muted"],
                        halign="left",
                        size_hint_y=None,
                        height=dp(20)
                    )
                )

            # حجم الملف وتاريخ رفعه
            file_panel.add_widget(
                make_label(
                    metadata_text,
                    lang,
                    11,
                    p["muted"],
                    halign="right",
                    size_hint_y=None,
                    height=dp(24)
                )
            )

            # زر فتح الملف
            button_text = (
                "قراءة الدرس داخل التطبيق" if is_pdf and lang == "ar"
                else "Ouvrir dans l'application" if is_pdf and lang == "fr"
                else "Read in app" if is_pdf
                else "فتح الملف" if lang == "ar"
                else "Ouvrir le fichier" if lang == "fr"
                else "Open file"
            )

            file_panel.add_widget(
                make_button(
                    button_text,
                    lang,
                    p["primary"],
                    p["white"],
                    lambda *_args,
                    url=file_url,
                    name=title,
                    file_item=dict(item),
                    subject=self.app.selected_subject:
                        self.app.open_study_file(
                            url,
                            name,
                            subject_key=subject,
                            item=file_item
                        ),
                    height=40
                )
            )

            # زر تنزيل الملف على جهاز الطالب
            download_button_text = (
                "تنزيل الدرس" if lang == "ar"
                else "Télécharger le cours" if lang == "fr"
                else "Download lesson"
            )

            file_panel.add_widget(
                make_button(
                    download_button_text,
                    lang,
                    p["secondary"],
                    p["text"],
                    lambda *_args,
                    url=file_url,
                    name=title,
                    original_filename=filename:
                        self.app.download_study_file(
                            url,
                            name,
                            original_filename
                        ),
                    height=40
                )
            )

            # زر المفضلة
            favorite_key = self.app.favorite_key(
                item,
                self.app.selected_subject
            )

            favorite_button_text = (
                "remove_favorite"
                if self.app.is_favorite(favorite_key)
                else "add_favorite"
            )

            file_panel.add_widget(
                make_button(
                    favorite_button_text,
                    lang,
                    p["accent"] if favorite_button_text == "add_favorite"
                    else p["secondary"],
                    p["white"] if favorite_button_text == "add_favorite"
                    else p["text"],
                    lambda *_args,
                    file_item=dict(item),
                    subject=self.app.selected_subject:
                        self.app.toggle_favorite(file_item, subject),
                    height=40
                )
            )

            self.files_container.add_widget(file_panel)

    def display_error(self, message):
        if message == "__NETWORK_ERROR__":
            self.show_status("network_error")
        else:
            self.show_status(message)


# ==========================================
# شاشة المفضلة
# ==========================================

class FavoritesScreen(BaseScreen):

    def refresh(self):
        super().refresh()
        self.clear_widgets()

        app = self.app
        p = app.palette
        lang = app.lang

        root = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(12)
        )

        header = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(46),
            spacing=dp(8)
        )
        header.add_widget(
            make_button(
                "back", lang, p["secondary"], p["text"],
                lambda *_: app.go("home"), height=42
            )
        )
        header.add_widget(
            make_label("favorites", lang, 21, p["text"], True)
        )
        root.add_widget(header)

        self.items_container = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
            size_hint_y=None,
            padding=[0, dp(5)]
        )
        self.items_container.bind(
            minimum_height=self.items_container.setter("height")
        )

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        scroll.add_widget(self.items_container)
        root.add_widget(scroll)
        root.add_widget(make_bottom_navigation(app, "favorites"))
        self.add_widget(root)

        self.render_favorites()

    def render_favorites(self):
        self.items_container.clear_widgets()
        app = self.app
        p = app.palette
        lang = app.lang
        favorites = app.get_favorites()

        if not favorites:
            self.items_container.add_widget(
                make_label(
                    "no_favorites", lang, 16, p["muted"],
                    size_hint_y=None, height=dp(100)
                )
            )
            return

        for key, item in favorites:
            title = item.get("title") or item.get("filename") or "ملف دراسي"
            filename = item.get("filename") or ""
            description = item.get("description") or ""
            subject_key = item.get("subject_key") or ""
            file_url = item.get("file_url") or ""

            panel_height = 26 + 38 + 24 + 76 + 21
            if description:
                panel_height += 30 + 7
            if filename:
                panel_height += 18 + 7

            panel = Panel(
                p["card"], orientation="vertical",
                padding=dp(13), spacing=dp(7),
                size_hint_y=None,
                height=dp(panel_height)
            )
            panel.add_widget(
                make_label(
                    title, lang, 16, p["text"], True,
                    halign="right", size_hint_y=None, height=dp(38)
                )
            )
            subject_line = "{}: {}".format(
                TRANSLATIONS.get(lang, {}).get("favorite_subject", "Subject"),
                TRANSLATIONS.get(lang, {}).get(subject_key, subject_key)
                if subject_key else ""
            )
            panel.add_widget(
                make_label(
                    subject_line, lang, 12, p["muted"],
                    halign="right", size_hint_y=None, height=dp(24)
                )
            )
            if description:
                panel.add_widget(
                    make_label(
                        description, lang, 11, p["muted"],
                        halign="right", size_hint_y=None, height=dp(30)
                    )
                )
            if filename:
                panel.add_widget(
                    make_label(
                        filename, lang, 10, p["muted"],
                        halign="left", size_hint_y=None, height=dp(18)
                    )
                )

            panel.add_widget(
                make_button(
                    "open_favorite_file",
                    lang, p["primary"], p["white"],
                    lambda *_args, url=file_url, name=title,
                    sk=subject_key, saved=dict(item):
                        app.open_study_file(
                            url, name, subject_key=sk, item=saved
                        ),
                    height=38
                )
            )
            panel.add_widget(
                make_button(
                    "remove_favorite", lang, p["secondary"], p["text"],
                    lambda *_args, favorite_id=key:
                        app.remove_favorite(favorite_id),
                    height=38
                )
            )
            self.items_container.add_widget(panel)


# ==========================================
# شاشة سجل القراءة
# ==========================================

class ReadingHistoryScreen(BaseScreen):

    def refresh(self):
        super().refresh()
        self.clear_widgets()

        app = self.app
        p = app.palette
        lang = app.lang

        root = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(10)
        )

        header = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(46),
            spacing=dp(8)
        )
        header.add_widget(
            make_button(
                "back", lang, p["secondary"], p["text"],
                lambda *_: app.go("home"), height=42
            )
        )
        header.add_widget(
            make_label("reading_history", lang, 19, p["text"], True)
        )
        root.add_widget(header)

        root.add_widget(
            make_button(
                "clear_history", lang, p["secondary"], p["text"],
                self.clear_history, height=40
            )
        )

        self.items_container = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            size_hint_y=None,
            padding=[0, dp(5)]
        )
        self.items_container.bind(
            minimum_height=self.items_container.setter("height")
        )

        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        scroll.add_widget(self.items_container)
        root.add_widget(scroll)
        root.add_widget(make_bottom_navigation(app, ""))
        self.add_widget(root)
        self.render_history()

    def render_history(self):
        self.items_container.clear_widgets()
        app = self.app
        p = app.palette
        lang = app.lang
        history = app.get_reading_history()

        if not history:
            self.items_container.add_widget(
                make_label(
                    "no_history", lang, 16, p["muted"],
                    size_hint_y=None, height=dp(100)
                )
            )
            return

        for key, item in history:
            title = item.get("title") or item.get("filename") or "ملف دراسي"
            filename = item.get("filename") or ""
            subject_key = item.get("subject_key") or ""
            file_url = item.get("file_url") or ""
            last_opened = item.get("last_opened") or ""

            panel_height = 26 + 36 + 22 + 22 + 72 + 28
            if filename:
                panel_height += 18 + 7

            panel = Panel(
                p["card"], orientation="vertical",
                padding=dp(13), spacing=dp(7),
                size_hint_y=None, height=dp(panel_height)
            )
            panel.add_widget(
                make_label(
                    title, lang, 15, p["text"], True,
                    halign="right", size_hint_y=None, height=dp(36)
                )
            )

            subject_name = TRANSLATIONS.get(lang, {}).get(
                subject_key, subject_key
            )
            subject_line = "{}: {}".format(
                TRANSLATIONS.get(lang, {}).get("favorite_subject", "Subject"),
                subject_name
            )
            panel.add_widget(
                make_label(
                    subject_line, lang, 11, p["muted"],
                    halign="right", size_hint_y=None, height=dp(22)
                )
            )

            date_line = "{}: {}".format(
                TRANSLATIONS.get(lang, {}).get("last_opened", "Last opened"),
                last_opened
            )
            panel.add_widget(
                make_label(
                    date_line, lang, 10, p["muted"],
                    halign="right", size_hint_y=None, height=dp(22)
                )
            )

            if filename:
                panel.add_widget(
                    make_label(
                        filename, lang, 10, p["muted"],
                        halign="left", size_hint_y=None, height=dp(18)
                    )
                )

            panel.add_widget(
                make_button(
                    "open_favorite_file", lang, p["primary"], p["white"],
                    lambda *_args, url=file_url, name=title,
                    sk=subject_key, saved=dict(item):
                        app.open_study_file(
                            url, name, subject_key=sk, item=saved
                        ),
                    height=36
                )
            )
            panel.add_widget(
                make_button(
                    "remove_history_item", lang, p["secondary"], p["text"],
                    lambda *_args, history_id=key:
                        app.remove_history_item(history_id),
                    height=36
                )
            )
            self.items_container.add_widget(panel)

    def clear_history(self, *_):
        self.app.clear_reading_history()


# ==========================================
# شاشة الملف الشخصي
# ==========================================

class ProfileScreen(BaseScreen):

    def refresh(self):
        super().refresh()
        self.clear_widgets()

        app = self.app
        p = app.palette
        lang = app.lang
        student = app.current_student or {}

        if not isinstance(student, dict):
            student = {}

        def value_for(*keys):
            for key in keys:
                value = student.get(key)
                if value not in (None, ""):
                    return str(value)

            return TRANSLATIONS[lang]["profile_no_data"]

        # بيانات الطالب
        first_name = value_for(
            "first_name", "firstname", "given_name"
        )

        last_name = value_for(
            "last_name", "lastname", "family_name"
        )

        no_data = TRANSLATIONS[lang]["profile_no_data"]

        full_name = " ".join(
            part for part in (first_name, last_name)
            if part != no_data
        ) or no_data

        # حالة الحساب
        raw_status = student.get(
            "status",
            student.get("account_status", "")
        )

        if (
            raw_status in ("approved", "active", "accepted")
            or student.get("is_active") is True
        ):
            status = TRANSLATIONS[lang]["profile_approved"]

        elif raw_status in ("pending", "waiting", "under_review"):
            status = TRANSLATIONS[lang]["profile_pending"]

        elif (
            raw_status in ("inactive", "rejected", "disabled")
            or student.get("is_active") is False
        ):
            status = TRANSLATIONS[lang]["profile_inactive"]

        else:
            status = (
                str(raw_status)
                if raw_status
                else TRANSLATIONS[lang]["profile_unknown"]
            )

        # الواجهة الرئيسية
        root = BoxLayout(
            orientation="vertical",
            padding=dp(18),
            spacing=dp(12)
        )

        # رأس الصفحة
        header = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(46),
            spacing=dp(8)
        )

        header.add_widget(make_button(
            "back",
            lang,
            p["secondary"],
            p["text"],
            lambda *_: app.go("home"),
            height=42
        ))

        header.add_widget(make_label(
            "profile",
            lang,
            21,
            p["text"],
            True
        ))

        root.add_widget(header)

        # زر تحديث بيانات الطالب
        refresh_text = (
            "تحديث البيانات"
            if lang == "ar"
            else "Actualiser les données"
            if lang == "fr"
            else "Refresh profile"
        )

        root.add_widget(make_button(
            refresh_text,
            lang,
            p["primary"],
            p["white"],
            self.refresh_profile,
            height=42
        ))

        # حرف لاتيني بسيط لتجنب رموز قد لا يدعمها الخط على بعض الأجهزة.
        about_button_text = "i  " + TRANSLATIONS[lang]["about_app"]
        root.add_widget(make_button(
            about_button_text,
            lang,
            p["secondary"],
            p["text"],
            lambda *_: app.show_about_app(),
            height=42
        ))

        # بيانات الملف الشخصي
        details = [
            ("profile_name", full_name),
            ("profile_first_name", first_name),
            ("profile_last_name", last_name),

            (
                "profile_university_number",
                value_for(
                    "university_number",
                    "student_number",
                    "registration_number"
                )
            ),

            ("profile_email", value_for("email")),
            ("profile_status", status)
        ]

        scroll_content = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            size_hint_y=None,
            padding=[0, dp(5)]
        )

        scroll_content.bind(
            minimum_height=scroll_content.setter("height")
        )

        for label_key, value in details:

            panel = Panel(
                p["card"],
                orientation="vertical",
                padding=dp(12),
                spacing=dp(5),
                size_hint_y=None,
                height=dp(92)
            )

            panel.add_widget(make_label(
                label_key,
                lang,
                12,
                p["muted"],
                size_hint_y=None,
                height=dp(26),
                halign="right"
            ))

            panel.add_widget(make_label(
                value,
                lang,
                15,
                p["text"],
                True,
                size_hint_y=None,
                height=dp(34),
                halign="right"
            ))

            scroll_content.add_widget(panel)

        # إحصائيات الطالب
        counts = [
            (
                "profile_favorites_count",
                str(len(app.get_favorites()))
            ),
            (
                "profile_history_count",
                str(len(app.get_reading_history()))
            )
        ]

        for label_key, value in counts:

            panel = Panel(
                p["secondary"],
                orientation="vertical",
                padding=dp(12),
                spacing=dp(4),
                size_hint_y=None,
                height=dp(86)
            )

            panel.add_widget(make_label(
                label_key,
                lang,
                13,
                p["text"],
                True,
                size_hint_y=None,
                height=dp(26)
            ))

            panel.add_widget(make_label(
                value,
                lang,
                17,
                p["text"],
                True,
                size_hint_y=None,
                height=dp(30)
            ))

            scroll_content.add_widget(panel)

        # منطقة التمرير
        scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(4)
        )

        scroll.add_widget(scroll_content)
        root.add_widget(scroll)

        # تسجيل الخروج
        root.add_widget(make_button(
            "logout",
            lang,
            p["primary"],
            p["white"],
            lambda *_: app.logout(),
            height=44
        ))

        root.add_widget(make_bottom_navigation(app, "profile"))
        self.add_widget(root)

    # ==========================================
    # تحديث بيانات الملف الشخصي من الخادم
    # ==========================================

    def refresh_profile(self, *_):

        # منع إرسال طلبات متكررة أثناء التحديث
        if getattr(self, "_profile_loading", False):
            return

        self._profile_loading = True

        self.app.api_request_async(
            "GET",
            "/me",
            None,
            self.profile_refresh_succeeded,
            self.profile_refresh_failed
        )

    def profile_refresh_succeeded(self, student):

        self._profile_loading = False

        if not isinstance(student, dict):
            self.app.show_message_text(
                "استجابة الخادم غير صالحة"
            )
            return

        # تحديث بيانات الطالب محلياً
        self.app.current_student = student

        # إعادة بناء شاشة الملف الشخصي
        self.refresh()

        success_message = (
            "تم تحديث بيانات الحساب بنجاح"
            if self.app.lang == "ar"
            else "Les données du compte ont été actualisées"
            if self.app.lang == "fr"
            else "Profile updated successfully"
        )

        self.app.show_message_text(success_message)

    def profile_refresh_failed(self, message):

        self._profile_loading = False

        self.app.show_api_error(message)


# ==========================================
# شاشة الإعدادات
# ==========================================

class SettingsScreen(BaseScreen):

    def refresh(self):
        super().refresh()
        self.clear_widgets()

        app = self.app
        p = app.palette
        lang = app.lang

        root = BoxLayout(
            orientation="vertical",
            padding=dp(25),
            spacing=dp(13)
        )

        root.add_widget(
            make_label(
                "settings", lang, 25, p["text"], True,
                size_hint_y=None, height=dp(65)
            )
        )

        root.add_widget(
            make_label(
                "choose_language", lang, 17, p["text"], True,
                size_hint_y=None, height=dp(40)
            )
        )

        languages = [
            ("ar", "🇩🇿 العربية"),
            ("fr", "🇫🇷 Français"),
            ("en", "🇬🇧 English")
        ]

        for code, name in languages:

            language_font = ARABIC_FONT if code == "ar" else LATIN_FONT

            button = Button(
                text=name,
                font_name=language_font,
                font_size=sp(15),
                color=(p["white"] if app.lang == code else p["text"]),
                background_normal="",
                background_down="",
                background_color=(
                    p["primary"] if app.lang == code else p["secondary"]
                ),
                size_hint_y=None,
                height=dp(48)
            )

            button.bind(
                on_release=lambda instance, selected=code:
                app.set_language(selected)
            )

            root.add_widget(button)

        root.add_widget(
            make_label(
                "choose_theme", lang, 17, p["text"], True,
                size_hint_y=None, height=dp(40)
            )
        )

        root.add_widget(
            make_button(
                "light", lang,
                p["primary"] if app.theme == "light" else p["secondary"],
                p["white"] if app.theme == "light" else p["text"],
                lambda *_: app.set_theme("light")
            )
        )

        root.add_widget(
            make_button(
                "dark", lang,
                p["primary"] if app.theme == "dark" else p["secondary"],
                p["white"] if app.theme == "dark" else p["text"],
                lambda *_: app.set_theme("dark")
            )
        )

        root.add_widget(
            make_button(
                "back", lang, p["primary"], p["white"],
                lambda *_: app.go_back()
            )
        )

        self.add_widget(root)


# ==========================================
# قارئ ملفات PDF داخل التطبيق
# ==========================================

class PdfViewerScreen(BaseScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.document = None
        self.page_number = 0
        self.zoom = 1.0
        self.pdf_title = ""
        self.search_matches = []
        self.search_index = -1
        self.loading = False

    def refresh(self):
        super().refresh()
        self.clear_widgets()

        app = self.app
        p = app.palette
        lang = app.lang

        root = BoxLayout(
            orientation="vertical",
            padding=dp(8),
            spacing=dp(7)
        )

        header = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(44),
            spacing=dp(6)
        )
        header.add_widget(make_button(
            "back", lang, p["secondary"], p["text"],
            lambda *_: app.return_from_pdf(), height=40
        ))
        header.add_widget(make_label(
            self.pdf_title or "PDF", lang, 13, p["text"], True
        ))
        header.add_widget(make_button(
            "ملء الشاشة" if lang == "ar" else
            "Plein écran" if lang == "fr" else "Full screen",
            lang, p["primary"], p["white"],
            self.toggle_fullscreen, height=40
        ))
        root.add_widget(header)

        tools = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(42),
            spacing=dp(5)
        )
        tools.add_widget(make_button(
            "−", lang, p["secondary"], p["text"],
            lambda *_: self.change_zoom(-0.2), height=40
        ))
        tools.add_widget(make_button(
            "+", lang, p["secondary"], p["text"],
            lambda *_: self.change_zoom(0.2), height=40
        ))
        self.page_input = TextInput(
            text="1", hint_text=translated("صفحة", lang), multiline=False,
            input_filter="int", size_hint_x=0.28,
            font_name=ARABIC_FONT if lang == "ar" else LATIN_FONT,
            font_size=sp(14), halign="center"
        )
        tools.add_widget(self.page_input)
        tools.add_widget(make_button(
            "انتقال" if lang == "ar" else
            "Aller" if lang == "fr" else "Go",
            lang, p["primary"], p["white"],
            self.go_to_page, height=40
        ))
        self.page_count_label = make_label(
            "0 / 0", lang, 12, p["muted"]
        )
        tools.add_widget(self.page_count_label)
        root.add_widget(tools)

        search_row = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(42),
            spacing=dp(5)
        )
        self.search_input = TextInput(
            hint_text=translated(
                "ابحث داخل الملف..." if lang == "ar" else
                "Rechercher dans le document..." if lang == "fr" else
                "Search in document...", lang
            ),
            multiline=False,
            size_hint_x=0.68,
            font_name=ARABIC_FONT if lang == "ar" else LATIN_FONT,
            font_size=sp(13)
        )
        search_row.add_widget(self.search_input)
        search_row.add_widget(make_button(
            "بحث" if lang == "ar" else
            "Chercher" if lang == "fr" else "Find",
            lang, p["primary"], p["white"],
            self.search_document, height=40
        ))
        search_row.add_widget(make_button(
            "التالي" if lang == "ar" else
            "Suivant" if lang == "fr" else "Next",
            lang, p["secondary"], p["text"],
            self.next_search_match, height=40
        ))
        root.add_widget(search_row)

        self.search_status = make_label(
            "", lang, 11, p["muted"],
            size_hint_y=None, height=dp(20)
        )
        root.add_widget(self.search_status)

        self.pdf_scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(5)
        )
        self.pdf_image = KivyImage(
            allow_stretch=True,
            keep_ratio=True,
            size_hint=(None, None)
        )
        self.pdf_scroll.add_widget(self.pdf_image)
        root.add_widget(self.pdf_scroll)

        navigation = BoxLayout(
            orientation="horizontal",
            size_hint_y=None,
            height=dp(44),
            spacing=dp(8)
        )
        navigation.add_widget(make_button(
            "السابق" if lang == "ar" else
            "Précédent" if lang == "fr" else "Previous",
            lang, p["secondary"], p["text"],
            lambda *_: self.change_page(-1), height=42
        ))
        navigation.add_widget(make_button(
            "التالي" if lang == "ar" else
            "Suivant" if lang == "fr" else "Next",
            lang, p["primary"], p["white"],
            lambda *_: self.change_page(1), height=42
        ))
        root.add_widget(navigation)
        self.add_widget(root)

        if self.document is not None:
            self.render_page()

    def open_pdf(self, url, title="", history_data=None):
        """تحميل بيانات PDF في خيط منفصل حتى لا تتجمد واجهة Kivy."""
        if fitz is None:
            self.app.show_message_text(
                "مكتبة PyMuPDF غير مثبتة. نفّذ: pip install pymupdf"
            )
            self.app.return_from_pdf()
            return

        # عرض الواجهة والعنوان فوراً قبل بدء التنزيل.
        self.pdf_title = title or "PDF"
        self.refresh()
        self.loading = True
        self.search_status.text = "جار تحميل الملف..."

        # تنزيل الملف يتم في الخلفية، أما إنشاء مستند PyMuPDF وعرضه
        # فيتم داخل خيط واجهة Kivy لتجنب مشاركة مستند بين الخيوط.
        def worker():
            try:
                request = urllib.request.Request(
                    url,
                    headers={"User-Agent": "UniversityLibrary/1.0"}
                )
                with urllib.request.urlopen(request, timeout=30) as response:
                    pdf_data = response.read()

                if not pdf_data:
                    raise ValueError("ملف PDF فارغ")

                Clock.schedule_once(
                    lambda dt: self._finish_open_pdf(
                        pdf_data, title, history_data
                    ),
                    0
                )

            except (urllib.error.URLError, OSError, socket.timeout):
                Clock.schedule_once(
                    lambda dt: self._pdf_open_error(
                        "تعذر الاتصال بالخادم"
                    ),
                    0
                )

            except Exception as error:
                message = str(error)
                Clock.schedule_once(
                    lambda dt: self._pdf_open_error(message), 0
                )

        threading.Thread(target=worker, daemon=True).start()

    def _finish_open_pdf(self, pdf_data, title, history_data):
        """إنشاء مستند PDF وعرضه بعد انتهاء التنزيل."""
        self.loading = False

        try:
            new_document = fitz.open(stream=pdf_data, filetype="pdf")

            if new_document.page_count < 1:
                new_document.close()
                raise ValueError("ملف PDF لا يحتوي على صفحات")

            if self.document is not None:
                try:
                    self.document.close()
                except Exception:
                    pass

            self.document = new_document
            self.page_number = 0
            self.zoom = 1.0
            self.pdf_title = title or "PDF"
            self.search_matches = []
            self.search_index = -1

            self.refresh()

            if history_data:
                self.app.record_reading(
                    history_data.get("file_url") or "",
                    title,
                    history_data.get("subject_key"),
                    item=history_data.get("item")
                )

        except Exception as error:
            self._pdf_open_error(str(error))

    def _pdf_open_error(self, message):
        self.loading = False
        self.app.show_message_text("تعذر فتح ملف PDF: " + message)
        self.app.return_from_pdf()

    def render_page(self):
        if self.document is None:
            return

        try:
            page = self.document.load_page(self.page_number)
            matrix = fitz.Matrix(self.zoom * 1.5, self.zoom * 1.5)
            pixmap = page.get_pixmap(matrix=matrix, alpha=False)
            image_data = pixmap.tobytes("png")
            texture = CoreImage(io.BytesIO(image_data), ext="png").texture

            self.pdf_image.texture = texture
            ratio = pixmap.height / max(1, pixmap.width)
            display_width = max(dp(280), Window.width - dp(28))
            self.pdf_image.size = (display_width, display_width * ratio)

            total = self.document.page_count
            self.page_count_label.text = f"{self.page_number + 1} / {total}"
            self.page_input.text = str(self.page_number + 1)
            self.pdf_scroll.scroll_y = 1

        except Exception as error:
            self.app.show_message_text("تعذر عرض الصفحة: " + str(error))

    def change_page(self, direction):
        if self.document is None:
            return
        target = self.page_number + direction
        if 0 <= target < self.document.page_count:
            self.page_number = target
            self.render_page()

    def go_to_page(self, *_):
        if self.document is None:
            return
        try:
            number = int(self.page_input.text)
            if 1 <= number <= self.document.page_count:
                self.page_number = number - 1
                self.render_page()
            else:
                self.app.show_message_text(
                    f"أدخل رقماً بين 1 و {self.document.page_count}"
                )
        except (TypeError, ValueError):
            self.app.show_message_text("أدخل رقم صفحة صحيحاً")

    def change_zoom(self, amount):
        self.zoom = min(3.0, max(0.5, self.zoom + amount))
        self.render_page()

    def search_document(self, *_):
        if self.document is None:
            return
        query = self.search_input.text.strip()
        if not query:
            self.search_status.text = "اكتب كلمة للبحث"
            return

        self.search_matches = []
        for page_index in range(self.document.page_count):
            page = self.document.load_page(page_index)
            for rect in page.search_for(query):
                self.search_matches.append((page_index, rect))

        self.search_index = 0 if self.search_matches else -1
        if not self.search_matches:
            self.search_status.text = "لم يتم العثور على الكلمة"
            return

        self.show_search_match()

    def next_search_match(self, *_):
        if not self.search_matches:
            self.search_document()
            return
        self.search_index = (self.search_index + 1) % len(self.search_matches)
        self.show_search_match()

    def show_search_match(self):
        page_index, _rect = self.search_matches[self.search_index]
        self.page_number = page_index
        self.render_page()
        self.search_status.text = (
            f"نتيجة {self.search_index + 1} من {len(self.search_matches)}"
        )

    def toggle_fullscreen(self, *_):
        Window.fullscreen = not bool(Window.fullscreen)


# ==========================================
# التطبيق الرئيسي
# ==========================================

class UniversityLibraryApp(App):

    # --------------------------------------
    # الاتصال بخادم FastAPI
    # --------------------------------------

    def api_request_async(
        self,
        method,
        path,
        payload,
        on_success,
        on_error
    ):
        """تنفيذ طلب HTTP في خيط منفصل حتى لا تتجمد واجهة Kivy."""

        def worker():
            try:
                headers = {
                    "Accept": "application/json"
                }

                request_data = None

                if payload is not None:
                    request_data = json.dumps(
                        payload,
                        ensure_ascii=False
                    ).encode("utf-8")

                    headers["Content-Type"] = "application/json"

                # إضافة رمز JWT عند توفره
                token = self.access_token

                if token:
                    headers["Authorization"] = f"Bearer {token}"

                url = self.api_url.rstrip("/") + "/" + path.lstrip("/")

                req = urllib.request.Request(
                    url,
                    data=request_data,
                    headers=headers,
                    method=method.upper()
                )

                with urllib.request.urlopen(
                    req,
                    timeout=20
                ) as response:

                    response_body = response.read().decode("utf-8")

                    if response_body:
                        result = json.loads(response_body)
                    else:
                        result = {}

                Clock.schedule_once(
                    lambda dt: on_success(result),
                    0
                )

            except urllib.error.HTTPError as error:
                try:
                    error_body = error.read().decode("utf-8")
                    error_data = json.loads(error_body)

                    message = error_data.get(
                        "detail",
                        str(error)
                    )

                except Exception:
                    message = str(error)

                if isinstance(message, list):
                    message = str(message)

                # بادئة تحمل رمز الحالة حتى يمكن التمييز بين 401 و403
                # وبين أخطاء الشبكة أثناء استعادة الجلسة.
                flagged = f"__HTTP_{error.code}__:{message}"

                Clock.schedule_once(
                    lambda dt, msg=flagged: on_error(msg),
                    0
                )

            except (urllib.error.URLError, socket.timeout, OSError):
                Clock.schedule_once(
                    lambda dt: on_error("__NETWORK_ERROR__"),
                    0
                )

            except Exception as error:
                message = str(error)

                Clock.schedule_once(
                    lambda dt, msg=message: on_error(msg),
                    0
                )

        threading.Thread(
            target=worker,
            daemon=True
        ).start()

    # --------------------------------------
    # بناء التطبيق
    # --------------------------------------

    def build(self):

        self.title = "University Library"

        self.api_url = API_BASE_URL
        self.access_token = None

        self.preferences = JsonStore(
            os.path.join(self.user_data_dir, "preferences.json")
        )
        self.favorites_store = JsonStore(
            os.path.join(self.user_data_dir, "favorites.json")
        )
        self.reading_history_store = JsonStore(
            os.path.join(self.user_data_dir, "reading_history.json")
        )
        self.session_store = JsonStore(
            os.path.join(self.user_data_dir, "session.json")
        )
        self.notifications_store = JsonStore(
            os.path.join(self.user_data_dir, "notifications.json")
        )

        self._notification_event = None
        self._notification_scan_busy = False
        self._notification_subject_index = 0
        self._notification_new_items = []

        # تحميل الرمز المحفوظ ليكون متاحاً قبل أي طلب.
        if self.session_store.exists("access_token"):
            try:
                self.access_token = self.session_store.get(
                    "access_token"
                ).get("value")
            except Exception:
                self.access_token = None

        self.lang = (
            self.preferences.get("language")["value"]
            if self.preferences.exists("language")
            else "ar"
        )
        self.theme = (
            self.preferences.get("theme")["value"]
            if self.preferences.exists("theme")
            else "light"
        )

        if self.lang not in TRANSLATIONS:
            self.lang = "ar"

        if self.theme not in ("light", "dark"):
            self.theme = "light"

        self.selected_subject = "contract"
        self.previous_screen = "login"
        self.pdf_previous_screen = "home"
        self.current_student = None

        self.update_palette()

        # انتقال أفقي موحد بين جميع شاشات التطبيق، بسرعة ونعومة.
        self.manager = ScreenManager(
            transition=SlideTransition(duration=0.22)
        )

        self.manager.add_widget(LoginScreen(name="login"))
        self.manager.add_widget(RegisterScreen(name="register"))
        self.manager.add_widget(HomeScreen(name="home"))
        self.manager.add_widget(SubjectsScreen(name="subjects"))
        self.manager.add_widget(SubjectScreen(name="subject"))
        self.manager.add_widget(FavoritesScreen(name="favorites"))
        self.manager.add_widget(ReadingHistoryScreen(name="history"))
        self.manager.add_widget(ProfileScreen(name="profile"))
        self.manager.add_widget(PdfViewerScreen(name="pdf"))
        self.manager.add_widget(SettingsScreen(name="settings"))

        self.manager.current = "login"

        for screen in self.manager.screens:
            screen.refresh()

        Window.clearcolor = self.palette["background"]

        Clock.schedule_once(lambda dt: self.restore_session(), 0)

        return self.manager

    # --------------------------------------
    # استعادة جلسة الطالب تلقائياً
    # --------------------------------------

    def restore_session(self):
        """التحقق من الجلسة المحفوظة عند تشغيل التطبيق."""

        if not self.access_token:
            return

        self.api_request_async(
            "GET",
            "/me",
            None,
            self.session_restore_succeeded,
            self.session_restore_failed
        )

    def session_restore_succeeded(self, student):
        """استقبال بيانات الطالب بعد التحقق من رمز الجلسة."""

        if not isinstance(student, dict):
            self.session_restore_failed("__INVALID_SESSION__")
            return

        self.current_student = student
        self.go("home")
        self.start_notification_monitor()

    def session_restore_failed(self, message):
        """معالجة فشل استعادة الجلسة."""

        # انقطاع الإنترنت لا يعني أن الرمز غير صالح.
        if message == "__NETWORK_ERROR__":
            self.show_api_error(message)
            return

        # حذف الرمز فقط إذا رفض الخادم الجلسة.
        if isinstance(message, str) and (
            message.startswith("__HTTP_401__:")
            or message.startswith("__HTTP_403__:")
            or message == "__INVALID_SESSION__"
        ):
            self.clear_session()

            self.go("login")

            self.show_message_text(
                "انتهت صلاحية الجلسة أو أصبحت غير صالحة. "
                "يرجى تسجيل الدخول مجدداً."
            )
            return

        # الأخطاء الأخرى لا تحذف الجلسة.
        self.show_api_error(message)

    # --------------------------------------
    # تسجيل الخروج
    # --------------------------------------

    def clear_session(self):
        """حذف رمز الجلسة محلياً."""

        self.stop_notification_monitor()

        if self.session_store.exists("access_token"):
            self.session_store.delete("access_token")

        self.access_token = None
        self.current_student = None

    def logout(self):
        """إنهاء الجلسة المحلية للطالب."""

        self.clear_session()
        self.selected_subject = "contract"
        self.previous_screen = "login"
        self.pdf_previous_screen = "home"
        self.go("login")

    # --------------------------------------
    # الألوان
    # --------------------------------------

    def update_palette(self):

        if self.theme == "light":

            self.palette = {
                "background": (0.95, 0.97, 0.99, 1),
                "card": (1, 1, 1, 1),
                "primary": (0.10, 0.23, 0.43, 1),
                "secondary": (0.89, 0.92, 0.96, 1),
                "accent": (0.75, 0.55, 0.22, 1),
                "text": (0.10, 0.15, 0.23, 1),
                "muted": (0.42, 0.47, 0.55, 1),
                "input": (0.94, 0.96, 0.98, 1),
                "white": (1, 1, 1, 1)
            }

        else:

            self.palette = {
                "background": (0.07, 0.09, 0.14, 1),
                "card": (0.12, 0.15, 0.22, 1),
                "primary": (0.15, 0.25, 0.42, 1),
                "secondary": (0.18, 0.22, 0.30, 1),
                "accent": (0.75, 0.55, 0.22, 1),
                "text": (0.94, 0.95, 0.98, 1),
                "muted": (0.67, 0.71, 0.78, 1),
                "input": (0.15, 0.18, 0.25, 1),
                "white": (1, 1, 1, 1)
            }

    # --------------------------------------
    # حفظ الإعدادات
    # --------------------------------------

    def save_preferences(self):

        self.preferences.put("language", value=self.lang)
        self.preferences.put("theme", value=self.theme)

    # --------------------------------------
    # تحديث الواجهات
    # --------------------------------------

    def refresh_all(self):

        self.update_palette()

        for screen in self.manager.screens:
            screen.refresh()

        Window.clearcolor = self.palette["background"]

    # --------------------------------------
    # تغيير اللغة
    # --------------------------------------

    def set_language(self, language):

        if language not in TRANSLATIONS:
            return

        self.lang = language

        self.save_preferences()
        self.refresh_all()

    # --------------------------------------
    # تغيير المظهر
    # --------------------------------------

    def set_theme(self, theme):

        if theme not in ("light", "dark"):
            return

        self.theme = theme

        self.save_preferences()
        self.refresh_all()

    # --------------------------------------
    # التنقل بين الشاشات
    # --------------------------------------

    def go(self, screen_name):

        if self.manager.current != "settings":
            self.previous_screen = self.manager.current

        # الانتقال للأمام: الشاشة الجديدة تدخل من اليمين إلى اليسار.
        if self.manager.current != screen_name:
            self.manager.transition.direction = "left"
            self.manager.current = screen_name

        self.manager.get_screen(screen_name).refresh()

    def go_back(self):

        target = self.previous_screen or "login"

        # الرجوع: حركة معاكسة للانتقال للأمام.
        if self.manager.current != target:
            self.manager.transition.direction = "right"
            self.manager.current = target

        self.manager.get_screen(target).refresh()

    # --------------------------------------
    # فتح مقياس
    # --------------------------------------

    def open_subject(self, subject_key):

        self.selected_subject = subject_key

        if self.manager.current != "subject":
            self.manager.transition.direction = "left"
            self.manager.current = "subject"
        self.manager.get_screen("subject").refresh()

    # --------------------------------------
    # إدارة الدروس المفضلة وحفظها محلياً
    # --------------------------------------

    def favorite_key(self, item, subject_key=None):
        unique_value = (
            item.get("id") or item.get("file_id") or item.get("file_url")
            or "{}|{}|{}".format(
                subject_key or "", item.get("filename") or "",
                item.get("title") or ""
            )
        )
        return hashlib.sha256(str(unique_value).encode("utf-8")).hexdigest()

    def is_favorite(self, key):
        return self.favorites_store.exists(key)

    def get_favorites(self):
        result = []
        for key in self.favorites_store.keys():
            try:
                record = self.favorites_store.get(key)
                item = record.get("item", {})
                if isinstance(item, dict):
                    result.append((key, item))
            except Exception:
                continue
        return result

    def toggle_favorite(self, item, subject_key):
        key = self.favorite_key(item, subject_key)
        if self.favorites_store.exists(key):
            self.favorites_store.delete(key)
            message = "removed_favorite"
        else:
            saved_item = {
                "id": item.get("id"),
                "file_id": item.get("file_id"),
                "title": item.get("title") or item.get("filename") or "ملف دراسي",
                "filename": item.get("filename") or "",
                "description": item.get("description") or "",
                "file_url": item.get("file_url") or "",
                "subject_key": subject_key
            }
            self.favorites_store.put(key, item=saved_item)
            message = "saved_favorite"

        self.show_message(message)
        if self.manager.current == "subject":
            self.manager.get_screen("subject").filter_files()
        elif self.manager.current == "favorites":
            self.manager.get_screen("favorites").refresh()

    def remove_favorite(self, key):
        if self.favorites_store.exists(key):
            self.favorites_store.delete(key)
        if self.manager.current == "favorites":
            self.manager.get_screen("favorites").refresh()

    # --------------------------------------
    # سجل القراءة وحفظه محلياً
    # --------------------------------------

    def reading_history_key(self, file_url, subject_key=None):
        value = "{}|{}".format(subject_key or "", file_url or "")
        return hashlib.sha256(value.encode("utf-8")).hexdigest()

    def record_reading(self, file_url, title="", subject_key=None, item=None):
        if not file_url:
            return

        source = item if isinstance(item, dict) else {}
        key = self.reading_history_key(file_url, subject_key)
        saved_item = {
            "title": (
                title or source.get("title")
                or source.get("filename") or "ملف دراسي"
            ),
            "filename": source.get("filename") or "",
            "description": source.get("description") or "",
            "file_url": file_url,
            "subject_key": subject_key or source.get("subject_key") or "",
            "last_opened": datetime.now().astimezone().strftime(
                "%Y-%m-%d %H:%M"
            )
        }

        self.reading_history_store.put(key, item=saved_item)

        # الاحتفاظ بآخر 100 درس تمت قراءته.
        records = self.get_reading_history()
        for old_key, _old_item in records[100:]:
            self.reading_history_store.delete(old_key)

        if self.manager.current == "history":
            self.manager.get_screen("history").refresh()

    def get_reading_history(self):
        result = []
        for key in self.reading_history_store.keys():
            try:
                record = self.reading_history_store.get(key)
                item = record.get("item", {})
                if isinstance(item, dict):
                    result.append((key, item))
            except Exception:
                continue
        result.sort(
            key=lambda pair: pair[1].get("last_opened", ""),
            reverse=True
        )
        return result

    def remove_history_item(self, key):
        if self.reading_history_store.exists(key):
            self.reading_history_store.delete(key)
        if self.manager.current == "history":
            self.manager.get_screen("history").refresh()

    def clear_reading_history(self):
        # list(...) لأن keys() يعيد عرضاً حياً على القاموس.
        for key in list(self.reading_history_store.keys()):
            self.reading_history_store.delete(key)
        if self.manager.current == "history":
            self.manager.get_screen("history").refresh()
        self.show_message("history_cleared")

    # --------------------------------------
    # نظام إشعارات الدروس الجديدة
    # --------------------------------------

    def _get_notification_state(self):
        try:
            if self.notifications_store.exists("state"):
                state = self.notifications_store.get("state")
                return {
                    "known_ids": state.get("known_ids", {}),
                    "items": state.get("items", []),
                    "unread": int(state.get("unread", 0))
                }
        except Exception:
            pass
        return {"known_ids": {}, "items": [], "unread": 0}

    def _save_notification_state(self, state):
        self.notifications_store.put(
            "state",
            known_ids=state.get("known_ids", {}),
            items=state.get("items", []),
            unread=int(state.get("unread", 0))
        )

    def get_unread_notifications_count(self):
        return self._get_notification_state().get("unread", 0)

    def start_notification_monitor(self):
        """بدء فحص المقاييس دورياً أثناء وجود جلسة صالحة."""
        if not self.access_token:
            return

        if self._notification_event is None:
            self._notification_event = Clock.schedule_interval(
                self.check_new_lessons, 300
            )

        # الفحص الأول يحدد الدروس الموجودة مسبقاً دون إزعاج الطالب.
        Clock.schedule_once(self.check_new_lessons, 2)

    def stop_notification_monitor(self):
        if self._notification_event is not None:
            self._notification_event.cancel()
            self._notification_event = None
        self._notification_scan_busy = False

    def check_new_lessons(self, *_):
        """فحص المقاييس التسعة بالتتابع لاكتشاف الملفات المضافة حديثاً."""
        if not self.access_token or self._notification_scan_busy:
            return

        self._notification_scan_busy = True
        self._notification_subject_index = 0
        self._notification_new_items = []
        self._scan_next_notification_subject()

    def _scan_next_notification_subject(self):
        if not self.access_token:
            self._notification_scan_busy = False
            return

        if self._notification_subject_index >= len(SUBJECTS):
            self._finish_notification_scan()
            return

        subject_key = SUBJECTS[self._notification_subject_index][0]
        self._notification_subject_index += 1

        self.load_subject_files(
            subject_key,
            lambda response, key=subject_key: self._notification_subject_loaded(key, response),
            lambda _error: self._scan_next_notification_subject()
        )

    def _notification_subject_loaded(self, subject_key, response):
        state = self._get_notification_state()
        known_ids = state.get("known_ids", {})
        files = response.get("files", []) if isinstance(response, dict) else []
        if not isinstance(files, list):
            files = []

        current_ids = []
        previous_ids = known_ids.get(subject_key)
        first_scan_for_subject = not isinstance(previous_ids, list)
        previous_set = set(str(value) for value in (previous_ids or []))

        for item in files:
            if not isinstance(item, dict):
                continue
            identifier = item.get("id")
            if identifier in (None, ""):
                identifier = item.get("file_url") or item.get("filename") or item.get("title")
            if identifier in (None, ""):
                continue

            identifier = str(identifier)
            current_ids.append(identifier)

            if not first_scan_for_subject and identifier not in previous_set:
                self._notification_new_items.append({
                    "subject_key": subject_key,
                    "title": str(item.get("title") or item.get("filename") or "درس جديد"),
                    "file_url": str(item.get("file_url") or ""),
                    "created_at": str(item.get("created_at") or "")
                })

        known_ids[subject_key] = current_ids
        state["known_ids"] = known_ids
        self._save_notification_state(state)
        self._scan_next_notification_subject()

    def _finish_notification_scan(self):
        self._notification_scan_busy = False
        new_items = self._notification_new_items
        self._notification_new_items = []

        if not new_items:
            return

        state = self._get_notification_state()
        saved_items = state.get("items", [])
        if not isinstance(saved_items, list):
            saved_items = []

        timestamp = datetime.now().astimezone().strftime("%Y-%m-%d %H:%M")
        for item in new_items:
            item["detected_at"] = timestamp
            item["read"] = False
            saved_items.insert(0, item)

        state["items"] = saved_items[:100]
        state["unread"] = sum(1 for item in state["items"] if not item.get("read", False))
        self._save_notification_state(state)

        if self.manager and self.manager.current == "home":
            self.manager.get_screen("home").refresh()

        count = len(new_items)
        template = TRANSLATIONS.get(self.lang, TRANSLATIONS["ar"]).get(
            "new_lessons_count", "تم رفع دروس جديدة: {count}"
        )
        self.show_message_text(template.format(count=count))

    def show_notifications(self):
        """عرض قائمة الدروس الجديدة التي رصدها التطبيق."""
        state = self._get_notification_state()
        items = state.get("items", [])
        lang = self.lang
        p = self.palette

        content = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
            padding=dp(12)
        )
        scroll = ScrollView(do_scroll_x=False, bar_width=dp(4))
        listing = BoxLayout(
            orientation="vertical",
            spacing=dp(8),
            size_hint_y=None
        )
        listing.bind(minimum_height=listing.setter("height"))

        if not items:
            listing.add_widget(make_label(
                "no_notifications", lang, 15, p["muted"],
                size_hint_y=None, height=dp(55)
            ))
        else:
            for item in items[:50]:
                if not isinstance(item, dict):
                    continue
                subject_name = translated(item.get("subject_key", ""), lang)
                title = item.get("title", "")
                row = BoxLayout(
                    orientation="vertical",
                    spacing=dp(3),
                    padding=dp(8),
                    size_hint_y=None,
                    height=dp(66)
                )
                row.add_widget(make_label(
                    subject_name, lang, 12, p["accent"], True,
                    size_hint_y=None, height=dp(22)
                ))
                row.add_widget(make_label(
                    title, lang, 14, p["text"], True,
                    size_hint_y=None, height=dp(28)
                ))
                listing.add_widget(row)

        scroll.add_widget(listing)
        content.add_widget(scroll)

        popup = Popup(
            title=translated("notifications", lang),
            content=content,
            size_hint=(0.9, 0.75),
            auto_dismiss=True
        )

        mark_button = make_button(
            "mark_notifications_read", lang, p["primary"], p["white"],
            lambda *_: self.mark_notifications_read(popup),
            height=dp(42)
        )
        content.add_widget(mark_button)
        popup.open()

    def mark_notifications_read(self, popup=None):
        state = self._get_notification_state()
        items = state.get("items", [])
        for item in items:
            if isinstance(item, dict):
                item["read"] = True
        state["items"] = items
        state["unread"] = 0
        self._save_notification_state(state)

        if popup is not None:
            popup.dismiss()
        if self.manager and self.manager.current == "home":
            self.manager.get_screen("home").refresh()

    # --------------------------------------
    # تحميل ملفات المقاييس وفتحها
    # --------------------------------------

    def load_subject_files(self, subject_key, on_success, on_error):
        subject_ids = {
            "contract": 1,
            "investment": 2,
            "consumer": 3,
            "stock": 4,
            "methodology": 5,
            "industrial": 6,
            "english": 7,
            "entrepreneurship": 8,
            "programming": 9
        }

        subject_id = subject_ids.get(subject_key)
        if subject_id is None:
            on_error("المقياس غير موجود")
            return

        self.api_request_async(
            "GET",
            f"/library/subjects/{subject_id}/files",
            None,
            on_success,
            on_error
        )

    def download_study_file(self, file_url, title="", filename=""):
        """تنزيل ملف دراسي مع عرض تقدم التحميل في واجهة Kivy."""

        if not file_url:
            self.show_message_text("رابط الملف غير متوفر")
            return

        if file_url.startswith(("http://", "https://")):
            url = file_url
        else:
            url = self.api_url.rstrip("/") + (
                file_url if file_url.startswith("/") else "/" + file_url
            )

        original_name = os.path.basename(
            urlparse(filename).path
        ) if filename else ""
        if not original_name:
            original_name = os.path.basename(urlparse(url).path)
        if not original_name:
            original_name = title or "study_file"

        original_name = re.sub(
            r'[<>:"/\\|?*\x00-\x1f]', "_", original_name
        ).strip(" .") or "study_file"

        if os.name == "nt":
            download_dir = os.path.join(
                os.path.expanduser("~"), "Downloads", "UniversityLibrary"
            )
        else:
            download_dir = os.path.join(self.user_data_dir, "Downloads")

        # نافذة تقدم التنزيل. كل تحديث للواجهة يتم عبر Clock من الخيط الرئيسي.
        progress_layout = BoxLayout(
            orientation="vertical", spacing=dp(12), padding=dp(18)
        )
        progress_label = Label(
            text=translated(
                "جارٍ تنزيل الملف... 0%" if self.lang == "ar"
                else "Téléchargement... 0%" if self.lang == "fr"
                else "Downloading... 0%", self.lang
            ),
            color=self.palette["text"],
            font_name=ARABIC_FONT if self.lang == "ar" else LATIN_FONT,
            halign="center", valign="middle", size_hint_y=None,
            height=dp(42)
        )
        progress_bar = ProgressBar(max=100, value=0, size_hint_y=None,
                                   height=dp(18))
        progress_layout.add_widget(progress_label)
        progress_layout.add_widget(progress_bar)
        progress_popup = Popup(
            title=translated(
                "تنزيل الملف" if self.lang == "ar"
                else "Téléchargement" if self.lang == "fr"
                else "Downloading", self.lang
            ),
            content=progress_layout, size_hint=(0.86, None), height=dp(145),
            auto_dismiss=False
        )
        progress_popup.open()

        def update_progress(percent, downloaded, total):
            percent = max(0, min(100, int(percent)))
            if self.lang == "ar":
                text_value = f"جارٍ التنزيل: {percent}%"
            elif self.lang == "fr":
                text_value = f"Téléchargement : {percent}%"
            else:
                text_value = f"Downloading: {percent}%"
            progress_bar.value = percent
            progress_label.text = text_value

        def finish(message, success=False):
            progress_popup.dismiss()
            self.show_message_text(message)

        def worker():
            destination = None
            temporary_path = None
            try:
                os.makedirs(download_dir, exist_ok=True)
                headers = {"User-Agent": "UniversityLibrary/1.0"}
                token = getattr(self, "access_token", None)
                if token:
                    headers["Authorization"] = f"Bearer {token}"

                request = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(request, timeout=60) as response:
                    total_header = response.headers.get("Content-Length")
                    try:
                        total_size = int(total_header) if total_header else 0
                    except (TypeError, ValueError):
                        total_size = 0

                    base, extension = os.path.splitext(original_name)
                    candidate = original_name
                    counter = 1
                    destination = os.path.join(download_dir, candidate)
                    while os.path.exists(destination):
                        candidate = f"{base}_{counter}{extension}"
                        destination = os.path.join(download_dir, candidate)
                        counter += 1

                    temporary_path = destination + ".part"
                    downloaded = 0
                    with open(temporary_path, "wb") as output:
                        while True:
                            chunk = response.read(64 * 1024)
                            if not chunk:
                                break
                            output.write(chunk)
                            downloaded += len(chunk)
                            if total_size > 0:
                                percent = downloaded * 100 / total_size
                                Clock.schedule_once(
                                    lambda dt, pc=percent, d=downloaded, t=total_size:
                                        update_progress(pc, d, t), 0
                                )
                            else:
                                # عندما لا يرسل الخادم الحجم، نعرض حالة التحميل دون نسبة مضللة.
                                Clock.schedule_once(
                                    lambda dt: setattr(
                                        progress_label, "text",
                                        "جارٍ تنزيل الملف..." if self.lang == "ar"
                                        else "Téléchargement..." if self.lang == "fr"
                                        else "Downloading..."
                                    ), 0
                                )

                os.replace(temporary_path, destination)
                temporary_path = None
                message = (
                    "تم تنزيل الملف بنجاح:\n" + destination
                    if self.lang == "ar"
                    else "Fichier téléchargé avec succès :\n" + destination
                    if self.lang == "fr"
                    else "File downloaded successfully:\n" + destination
                )
                Clock.schedule_once(lambda dt, msg=message: finish(msg, True), 0)

            except urllib.error.HTTPError as error:
                message = f"تعذر تنزيل الملف: HTTP {error.code}: {error.reason}"
                Clock.schedule_once(lambda dt, msg=message: finish(msg), 0)
            except Exception as error:
                message = f"تعذر تنزيل الملف: {error}"
                Clock.schedule_once(lambda dt, msg=message: finish(msg), 0)
            finally:
                if temporary_path and os.path.exists(temporary_path):
                    try:
                        os.remove(temporary_path)
                    except OSError:
                        pass

        threading.Thread(target=worker, daemon=True).start()

    def open_study_file(self, file_url, title="", subject_key=None, item=None):
        if not file_url:
            self.show_message_text("رابط الملف غير متوفر")
            return

        if file_url.startswith(("http://", "https://")):
            url = file_url
        else:
            url = API_BASE_URL + (
                file_url if file_url.startswith("/") else "/" + file_url
            )

        extension = os.path.splitext(urlparse(url).path)[1].lower()
        effective_subject = subject_key or (
            self.selected_subject
            if self.manager.current == "subject" else ""
        )

        if extension == ".pdf":
            if fitz is None:
                self.show_message_text(
                    "لقراءة PDF داخل التطبيق، افتح CMD وثبّت المكتبة بالأمر: "
                    "pip install pymupdf"
                )
                return

            # حفظ الشاشة التي فُتح منها الملف للعودة إليها بعد إغلاق PDF.
            current_screen = self.manager.current
            if current_screen in ("subject", "favorites", "history"):
                self.pdf_previous_screen = current_screen
            else:
                self.pdf_previous_screen = "home"

            self.manager.transition.direction = "left"
            self.manager.current = "pdf"
            self.manager.get_screen("pdf").open_pdf(
                url, title,
                history_data={
                    "file_url": file_url,
                    "subject_key": effective_subject,
                    "item": item
                }
            )
            return

        try:
            opened = webbrowser.open(url)
            if opened:
                self.record_reading(
                    file_url, title, effective_subject, item=item
                )
            else:
                self.show_message_text(
                    "تعذر فتح الملف. تحقق من وجود متصفح على الجهاز."
                )
        except Exception as error:
            self.show_message_text("تعذر فتح الملف: " + str(error))

    def return_from_pdf(self):
        previous = getattr(self, "pdf_previous_screen", "home")
        allowed_screens = ("subject", "favorites", "history")

        if previous not in allowed_screens:
            previous = "home"

        self.manager.transition.direction = "right"
        self.manager.current = previous
        self.manager.get_screen(previous).refresh()

    def on_stop(self):
        self.stop_notification_monitor()

    # --------------------------------------
    # رسائل الأخطاء
    # --------------------------------------

    def show_api_error(self, detail):
        text = str(detail or "")

        # إزالة بادئة رمز الحالة إن وُجدت.
        if text.startswith("__HTTP_"):
            text = text.split(":", 1)[1].strip() if ":" in text else ""

        known_errors = {
            "__NETWORK_ERROR__": "network_error",
            "البريد الإلكتروني أو كلمة المرور غير صحيحة": "bad_credentials",
            "حسابك قيد المراجعة، يرجى انتظار موافقة الإدارة": "pending_account",
            "حسابك قيد المراجعة. يرجى انتظار موافقة الإدارة.": "pending_account",
            "هذا الحساب غير مفعل": "inactive_account",
            "البريد الإلكتروني مسجل مسبقاً": "duplicate_email",
            "رقم التسجيل الجامعي مسجل مسبقاً": "duplicate_number",
            "رقم التسجيل يجب أن يتكون من 12 رقماً": "invalid_number",
        }

        key = known_errors.get(text)
        if key:
            message = TRANSLATIONS[self.lang][key]
        elif text:
            message = text
        else:
            message = TRANSLATIONS[self.lang]["network_error"]

        self.show_message_text(message)

    def show_about_app(self):
        """عرض معلومات التطبيق والمطور والإصدار بثلاث لغات."""
        lang = self.lang if self.lang in TRANSLATIONS else "ar"
        p = self.palette

        content = BoxLayout(
            orientation="vertical",
            spacing=dp(10),
            padding=dp(12)
        )

        scroll_content = BoxLayout(
            orientation="vertical",
            spacing=dp(12),
            size_hint_y=None,
            padding=[dp(2), dp(4)]
        )
        scroll_content.bind(
            minimum_height=scroll_content.setter("height")
        )

        title = make_label(
            "about_title", lang, 19, p["primary"], True,
            size_hint_y=None, height=dp(42)
        )
        scroll_content.add_widget(title)

        sections = [
            ("about_developer", "about_developer_name"),
            ("about_purpose", "about_purpose_text"),
            ("about_audience", "about_audience_text"),
            ("about_features", "about_features_text"),
        ]

        for heading_key, body_key in sections:
            panel = Panel(
                p["card"],
                orientation="vertical",
                spacing=dp(5),
                padding=dp(10),
                size_hint_y=None,
                height=dp(116 if body_key == "about_purpose_text" or body_key == "about_features_text" else 82)
            )
            panel.add_widget(make_label(
                heading_key, lang, 13, p["primary"], True,
                size_hint_y=None, height=dp(25),
                halign="right" if lang == "ar" else "left"
            ))
            panel.add_widget(make_label(
                body_key, lang, 12, p["text"],
                size_hint_y=None, height=dp(68 if body_key == "about_purpose_text" or body_key == "about_features_text" else 38),
                halign="right" if lang == "ar" else "left"
            ))
            scroll_content.add_widget(panel)

        metadata = Panel(
            p["secondary"],
            orientation="vertical",
            spacing=dp(5),
            padding=dp(10),
            size_hint_y=None,
            height=dp(92)
        )
        version_text = TRANSLATIONS[lang]["about_version"] + ": 1.0.0"
        updated_text = TRANSLATIONS[lang]["about_updated"] + ": 21/12/2026"
        metadata.add_widget(make_label(
            version_text, lang, 12, p["text"], True,
            size_hint_y=None, height=dp(30)
        ))
        metadata.add_widget(make_label(
            updated_text, lang, 11, p["text"],
            size_hint_y=None, height=dp(30)
        ))
        scroll_content.add_widget(metadata)

        # قسم التطوع: يتيح للطالب التواصل مباشرة مع المطور عبر واتساب.
        volunteer_panel = Panel(
            p["card"],
            orientation="vertical",
            spacing=dp(7),
            padding=dp(10),
            size_hint_y=None,
            height=dp(170)
        )
        volunteer_panel.add_widget(make_label(
            "about_volunteer_title", lang, 13, p["primary"], True,
            size_hint_y=None, height=dp(28),
            halign="right" if lang == "ar" else "left"
        ))
        volunteer_panel.add_widget(make_label(
            "about_volunteer_text", lang, 11, p["text"],
            size_hint_y=None, height=dp(62),
            halign="right" if lang == "ar" else "left"
        ))

        def contact_developer(*_):
            phone = "213798915204"
            if lang == "ar":
                message = "مرحباً، أرغب في التطوع أو تقديم فكرة للمساهمة في تطوير تطبيق المكتبة الجامعية."
            elif lang == "fr":
                message = "Bonjour, je souhaite contribuer bénévolement ou proposer une idée pour améliorer l'application Bibliothèque universitaire."
            else:
                message = "Hello, I would like to volunteer or suggest an idea to help improve the University Library app."

            whatsapp_url = (
                "https://wa.me/" + phone + "?text=" + quote(message)
            )
            webbrowser.open(whatsapp_url)

        volunteer_panel.add_widget(make_button(
            "about_volunteer_contact", lang,
            p["primary"], p["white"],
            contact_developer, height=44
        ))
        scroll_content.add_widget(volunteer_panel)

        scroll_content.add_widget(make_label(
            "about_rights", lang, 10, p["muted"],
            size_hint_y=None, height=dp(28)
        ))

        scroll = ScrollView(
            do_scroll_x=False,
            bar_width=dp(4)
        )
        scroll.add_widget(scroll_content)
        content.add_widget(scroll)

        close_button = make_button(
            "about_close", lang, p["primary"], p["white"],
            lambda *_: popup.dismiss(), height=42
        )
        content.add_widget(close_button)

        popup = Popup(
            title=translated("about_app", lang),
            title_font=ARABIC_FONT if lang == "ar" else LATIN_FONT,
            title_size=sp(16),
            content=content,
            size_hint=(0.92, 0.82),
            auto_dismiss=True
        )
        popup.open()

    def show_message_text(self, message):
        popup = Popup(
            title=translated("app_name", self.lang),
            content=make_label(
                message, self.lang, 15, self.palette["text"]
            ),
            size_hint=(0.88, 0.32),
            auto_dismiss=True
        )
        popup.open()

    # --------------------------------------
    # رسائل التطبيق
    # --------------------------------------

    def show_message(self, message_key):
        message = TRANSLATIONS.get(self.lang, {}).get(
            message_key, message_key
        )
        self.show_message_text(message)


# ==========================================
# تشغيل التطبيق
# ==========================================

if __name__ == "__main__":
    UniversityLibraryApp().run()