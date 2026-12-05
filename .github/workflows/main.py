import json
import os
import platform
import flet as ft

try:
    import flet_webview as fwv
    HAS_WEBVIEW = True
except ImportError:
    HAS_WEBVIEW = False


def get_steamos_dir() -> str:
    """Створює і повертає шлях до папки SteamOS у внутрішній пам'яті (поруч з Android / MIUI)."""
    if platform.system() == "Android":
        base_dir = "/storage/emulated/0/SteamOS"
    else:
        base_dir = os.path.join(os.getcwd(), "SteamOS")

    os.makedirs(base_dir, exist_ok=True)
    os.makedirs(os.path.join(base_dir, "apps"), exist_ok=True)
    os.makedirs(os.path.join(base_dir, "steam_data"), exist_ok=True)
    return base_dir


STEAMOS_DIR = get_steamos_dir()
DATA_FILE = os.path.join(STEAMOS_DIR, "apps.json")

DEFAULT_APPS = [
    {
        "title": "Roblox",
        "package": "com.roblox.client",
        "icon": "SPORTS_ESPORTS",
        "accent": "#2563EB",
        "tag": "ONLINE",
    },
    {
        "title": "PojavLauncher",
        "package": "net.kdt.pojavlaunch",
        "icon": "VIEW_IN_AR",
        "accent": "#16A34A",
        "tag": "JAVA",
    },
    {
        "title": "Winlator",
        "package": "com.winlator",
        "icon": "DESKTOP_WINDOWS",
        "accent": "#D97706",
        "tag": "PC EMU",
    },
    {
        "title": "Steam Link",
        "package": "com.valvesoftware.steamlink",
        "icon": "CLOUD_QUEUE",
        "accent": "#1B2838",
        "tag": "STEAM",
    },
]

ICON_CHOICES = {
    "SPORTS_ESPORTS": ft.Icons.SPORTS_ESPORTS,
    "VIEW_IN_AR": ft.Icons.VIEW_IN_AR,
    "DESKTOP_WINDOWS": ft.Icons.DESKTOP_WINDOWS,
    "CLOUD_QUEUE": ft.Icons.CLOUD_QUEUE,
    "PHOTO_CAMERA": ft.Icons.PHOTO_CAMERA,
    "ROCKET_LAUNCH": ft.Icons.ROCKET_LAUNCH,
    "VIDEOGAME_ASSET": ft.Icons.VIDEOGAME_ASSET,
    "APPS": ft.Icons.APPS,
}

KEYBOARD_ROWS = [
    ["1", "2", "3", "4", "5", "6", "7", "8", "9", "0", "⌫"],
    ["q", "w", "e", "r", "t", "y", "u", "i", "o", "p", "/"],
    ["a", "s", "d", "f", "g", "h", "j", "k", "l", ".", "-"],
    ["z", "x", "c", "v", "b", "n", "m", ".com", ".ua", "ПРОБІЛ", "ПЕРЕЙТИ"],
]


def load_apps():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except Exception:
            pass
    save_apps(list(DEFAULT_APPS))
    return list(DEFAULT_APPS)


def save_apps(apps_list):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(apps_list, f, ensure_ascii=False, indent=2)


def main(page: ft.Page):
    page.title = "SteamOS Deck"
    page.bgcolor = "#0B0E14"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.DARK

    apps = load_apps()
    current_tab = 0
    selected_game_idx = 0
    selected_setting_idx = 0
    controller_profile = "DualSense / DS4 v2"

    browser_url = "https://store.steampowered.com"
    kb_visible = True
    kb_row = 1
    kb_col = 0

    add_modal_open = False
    new_title_field = ft.TextField(label="Назва гри або програми", hint_text="Наприклад: Standoff 2", border_color="#38BDF8")
    new_pkg_field = ft.TextField(label="Package Name", hint_text="com.axlebolt.standoff2", border_color="#38BDF8")
    new_icon_dropdown = ft.Dropdown(
        label="Іконка",
        value="VIDEOGAME_ASSET",
        options=[ft.dropdown.Option(k) for k in ICON_CHOICES.keys()],
    )

    def launch_package_or_store(pkg: str):
        if pkg == "com.android.camera":
            page.launch_url("intent:#Intent;action=android.media.action.IMAGE_CAPTURE;end")
            return
        uri = f"intent:#Intent;package={pkg};action=android.intent.action.MAIN;category=android.intent.category.LAUNCHER;end"
        page.launch_url(uri)

    def open_play_store_package(pkg: str):
        page.launch_url(f"market://details?id={pkg}")

    tab_names = [
        ("Бібліотека", ft.Icons.GRID_VIEW_ROUNDED),
        ("Steam", ft.Icons.BOLT_ROUNDED),
        ("Браузер", ft.Icons.PUBLIC_ROUNDED),
        ("Камера", ft.Icons.CAMERA_ALT_ROUNDED),
        ("Налаштування", ft.Icons.SETTINGS_ROUNDED),
    ]
    tab_controls = []

    def switch_tab(idx: int):
        nonlocal current_tab
        current_tab = idx % len(tab_names)
        render_view()

    for i, (label, icon) in enumerate(tab_names):
        btn = ft.Container(
            padding=ft.padding.symmetric(horizontal=14, vertical=8),
            border_radius=20,
            on_click=lambda e, index=i: switch_tab(index),
            content=ft.Row(
                spacing=6,
                controls=[
                    ft.Icon(icon, size=18),
                    ft.Text(label, size=13, weight=ft.FontWeight.W_600),
                ],
            ),
        )
        tab_controls.append(btn)

    top_bar = ft.Container(
        bgcolor="#111622",
        padding=ft.padding.symmetric(horizontal=22, vertical=10),
        border=ft.border.only(bottom=ft.BorderSide(1, "#1E293B")),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            controls=[
                ft.Row(
                    spacing=10,
                    controls=[
                        ft.Icon(ft.Icons.VIDEOGAME_ASSET_ROUNDED, color="#38BDF8", size=24),
                        ft.Text("STEAMOS DECK", size=17, weight=ft.FontWeight.BOLD, color="#F8FAFC"),
                        ft.Container(
                            bgcolor="#1E293B",
                            padding=ft.padding.symmetric(horizontal=8, vertical=3),
                            border_radius=6,
                            content=ft.Text("L1 / R1", size=11, color="#94A3B8"),
                        ),
                    ],
                ),
                ft.Row(spacing=6, controls=tab_controls),
                ft.Row(
                    spacing=12,
                    controls=[
                        ft.Icon(ft.Icons.BLUETOOTH_CONNECTED_ROUNDED, color="#38BDF8", size=18),
                        ft.Icon(ft.Icons.WIFI_ROUNDED, color="#E2E8F0", size=18),
                        ft.Icon(ft.Icons.BATTERY_CHARGING_FULL_ROUNDED, color="#4ADE80", size=20),
                    ],
                ),
            ],
        ),
    )

    game_cards_row = ft.Row(spacing=20, scroll=ft.ScrollMode.AUTO, vertical_alignment=ft.CrossAxisAlignment.CENTER)

    def build_library_view():
        game_cards_row.controls.clear()
        for idx, app in enumerate(apps):
            is_sel = idx == selected_game_idx
            icon_obj = ICON_CHOICES.get(app.get("icon", "APPS"), ft.Icons.APPS)
            accent = app.get("accent", "#38BDF8")

            card = ft.Container(
                width=225,
                height=255,
                border_radius=18,
                bgcolor="#1E293B" if is_sel else "#151C2B",
                border=ft.border.all(3 if is_sel else 1, "#38BDF8" if is_sel else "#263147"),
                scale=1.06 if is_sel else 0.98,
                animate_scale=ft.Animation(140, ft.AnimationCurve.EASE_OUT),
                padding=18,
                on_click=lambda e, i=idx: launch_card(i),
                content=ft.Column(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Container(
                                    width=52,
                                    height=52,
                                    border_radius=14,
                                    bgcolor=accent,
                                    alignment=ft.alignment.center,
                                    content=ft.Icon(icon_obj, size=28, color="#FFFFFF"),
                                ),
                                ft.Container(
                                    bgcolor="#0F172A",
                                    padding=ft.padding.symmetric(horizontal=9, vertical=4),
                                    border_radius=8,
                                    content=ft.Text(app.get("tag", "APP"), size=10, color="#38BDF8", weight=ft.FontWeight.BOLD),
                                ),
                            ],
                        ),
                        ft.Column(
                            spacing=3,
                            controls=[
                                ft.Text(app["title"], size=19, weight=ft.FontWeight.BOLD, color="#F8FAFC"),
                                ft.Text(app["package"], size=11, color="#64748B", max_lines=1, overflow=ft.TextOverflow.ELLIPSIS),
                            ],
                        ),
                        ft.Container(
                            bgcolor="#38BDF8" if is_sel else "#0F172A",
                            padding=ft.padding.symmetric(vertical=8),
                            border_radius=10,
                            alignment=ft.alignment.center,
                            content=ft.Row(
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=6,
                                controls=[
                                    ft.Icon(ft.Icons.PLAY_ARROW_ROUNDED, size=18, color="#0B0E14" if is_sel else "#94A3B8"),
                                    ft.Text(
                                        "ЗАПУСТИТИ (X / A)",
                                        size=12,
                                        weight=ft.FontWeight.BOLD,
                                        color="#0B0E14" if is_sel else "#94A3B8",
                                    ),
                                ],
                            ),
                        ),
                    ],
                ),
            )
            game_cards_row.controls.append(card)

        return ft.Container(
            expand=True,
            padding=ft.padding.symmetric(horizontal=30, vertical=18),
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Text(f"Бібліотека | Дані: {STEAMOS_DIR}", size=13, color="#94A3B8"),
                            ft.ElevatedButton(
                                text="Додати програму",
                                icon=ft.Icons.ADD_CIRCLE_OUTLINE_ROUNDED,
                                bgcolor="#1E293B",
                                color="#38BDF8",
                                on_click=lambda e: open_add_dialog(),
                            ),
                        ],
                    ),
                    ft.Container(height=10),
                    game_cards_row,
                ],
            ),
        )

    def launch_card(idx: int):
        nonlocal selected_game_idx
        selected_game_idx = idx
        render_view()
        launch_package_or_store(apps[selected_game_idx]["package"])

    def build_steam_view():
        return ft.Container(
            expand=True,
            padding=ft.padding.symmetric(horizontal=32, vertical=20),
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=18,
                controls=[
                    ft.Row(
                        spacing=12,
                        controls=[
                            ft.Icon(ft.Icons.BOLT_ROUNDED, color="#38BDF8", size=28),
                            ft.Text("Steam Центр для Redmi Note 7", size=22, weight=ft.FontWeight.BOLD),
                        ],
                    ),
                    ft.Text(
                        "Нативний ПК-клієнт Steam працює на x86/Windows. На Android для гри в Steam-ігри використовуй Steam Link (стрімінг з ПК + геймпад) або Winlator для запуску локальних збірок.",
                        size=13,
                        color="#94A3B8",
                    ),
                    ft.Row(
                        spacing=16,
                        controls=[
                            ft.Container(
                                expand=True,
                                padding=20,
                                border_radius=16,
                                bgcolor="#151C2B",
                                border=ft.border.all(1, "#2A364F"),
                                content=ft.Column(
                                    spacing=12,
                                    controls=[
                                        ft.Icon(ft.Icons.CLOUD_DONE_ROUNDED, color="#38BDF8", size=32),
                                        ft.Text("Steam Link", size=18, weight=ft.FontWeight.BOLD),
                                        ft.Text("Запуск ігор зі Steam на екрані смартфона з повним керуванням через DualSense / DS4 v2 / GameSir.", size=12, color="#94A3B8"),
                                        ft.Row(
                                            spacing=10,
                                            controls=[
                                                ft.ElevatedButton(
                                                    text="Відкрити Steam Link",
                                                    icon=ft.Icons.PLAY_ARROW_ROUNDED,
                                                    bgcolor="#38BDF8",
                                                    color="#0B0E14",
                                                    on_click=lambda e: launch_package_or_store("com.valvesoftware.steamlink"),
                                                ),
                                                ft.OutlinedButton(
                                                    text="Встановити з Google Play",
                                                    icon=ft.Icons.DOWNLOAD_ROUNDED,
                                                    on_click=lambda e: open_play_store_package("com.valvesoftware.steamlink"),
                                                ),
                                            ],
                                        ),
                                    ],
                                ),
                            ),
                            ft.Container(
                                expand=True,
                                padding=20,
                                border_radius=16,
                                bgcolor="#151C2B",
                                border=ft.border.all(1, "#2A364F"),
                                content=ft.Column(
                                    spacing=12,
                                    controls=[
                                        ft.Icon(ft.Icons.COMPUTER_ROUNDED, color="#F59E0B", size=32),
                                        ft.Text("Winlator (Локальний запуск)", size=18, weight=ft.FontWeight.BOLD),
                                        ft.Text("Запуск Windows-програм та легких ігор напряму на процесорі Snapdragon 660.", size=12, color="#94A3B8"),
                                        ft.Row(
                                            spacing=10,
                                            controls=[
                                                ft.ElevatedButton(
                                                    text="Запустити Winlator",
                                                    icon=ft.Icons.PLAY_ARROW_ROUNDED,
                                                    bgcolor="#F59E0B",
                                                    color="#0B0E14",
                                                    on_click=lambda e: launch_package_or_store("com.winlator"),
                                                ),
                                                ft.OutlinedButton(
                                                    text="Магазин Steam (Web)",
                                                    icon=ft.Icons.LANGUAGE_ROUNDED,
                                                    on_click=lambda e: open_steam_in_browser(),
                                                ),
                                            ],
                                        ),
                                    ],
                                ),
                            ),
                        ],
                    ),
                ],
            ),
        )

    def open_steam_in_browser():
        nonlocal browser_url
        browser_url = "https://store.steampowered.com"
        switch_tab(2)
        navigate_browser(browser_url)

    url_display = ft.TextField(
        value=browser_url,
        height=36,
        text_size=13,
        content_padding=ft.padding.symmetric(horizontal=12, vertical=4),
        border_radius=10,
        bgcolor="#0B0E14",
        border_color="#334155",
        expand=True,
        read_only=True,
    )

    webview_holder = ft.Container(expand=True, bgcolor="#0F172A")

    def navigate_browser(raw_text: str):
        nonlocal browser_url
        text = raw_text.strip()
        if not text:
            return
        if "." in text and " " not in text:
            browser_url = text if text.startswith("http") else f"https://{text}"
        else:
            browser_url = f"https://www.google.com/search?q={text.replace(' ', '+')}"
        url_display.value = browser_url
        if HAS_WEBVIEW:
            webview_holder.content = fwv.WebView(url=browser_url, expand=True)
        else:
            webview_holder.content = ft.Center(
                child=ft.Text(
                    f"Вбудований браузер SteamOS\nАдреса: {browser_url}",
                    color="#94A3B8",
                    text_align=ft.TextAlign.CENTER,
                )
            )
        page.update()

    def press_virtual_key(key_val: str):
        cur = url_display.value or ""
        if key_val == "⌫":
            url_display.value = cur[:-1]
        elif key_val == "ПРОБІЛ":
            url_display.value = cur + " "
        elif key_val == "ПЕРЕЙТИ":
            navigate_browser(cur)
        else:
            url_display.value = cur + key_val
        page.update()

    def build_gamepad_keyboard():
        rows_ui = []
        for r_idx, row in enumerate(KEYBOARD_ROWS):
            row_btns = []
            for c_idx, key_label in enumerate(row):
                is_focused = (r_idx == kb_row and c_idx == kb_col)
                is_action = key_label in ("⌫", "ПРОБІЛ", "ПЕРЕЙТИ")
                btn = ft.Container(
                    expand=2 if key_label in ("ПРОБІЛ", "ПЕРЕЙТИ") else 1,
                    height=36,
                    margin=2,
                    border_radius=8,
                    bgcolor="#38BDF8" if is_focused else ("#1E293B" if is_action else "#151C2C"),
                    border=ft.border.all(2 if is_focused else 1, "#FFFFFF" if is_focused else "#2A364F"),
                    alignment=ft.alignment.center,
                    on_click=lambda e, k=key_label: press_virtual_key(k),
                    content=ft.Text(
                        key_label,
                        size=12,
                        weight=ft.FontWeight.BOLD,
                        color="#0B0E14" if is_focused else "#F1F5F9",
                    ),
                )
                row_btns.append(btn)
            rows_ui.append(ft.Row(spacing=2, controls=row_btns))

        return ft.Container(
            height=190,
            bgcolor="#0D121D",
            padding=ft.padding.symmetric(horizontal=14, vertical=6),
            border=ft.border.only(top=ft.BorderSide(2, "#38BDF8")),
            content=ft.Column(spacing=2, controls=rows_ui),
        )

    def build_browser_view():
        if webview_holder.content is None:
            if HAS_WEBVIEW:
                webview_holder.content = fwv.WebView(url=browser_url, expand=True)
            else:
                webview_holder.content = ft.Center(
                    child=ft.Text(
                        f"Вбудований браузер SteamOS\nПоточна адреса: {browser_url}",
                        color="#94A3B8",
                        text_align=ft.TextAlign.CENTER,
                    )
                )

        controls = [
            ft.Container(
                bgcolor="#161D2C",
                padding=ft.padding.symmetric(horizontal=14, vertical=6),
                content=ft.Row(
                    spacing=8,
                    controls=[
                        ft.IconButton(ft.Icons.HOME_ROUNDED, icon_size=18, on_click=lambda e: navigate_browser("https://store.steampowered.com")),
                        ft.IconButton(ft.Icons.SEARCH