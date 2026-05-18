# app.py
import flet as ft
import core
import storage_client as storage
import urllib.parse
from datetime import datetime

def main(page: ft.Page):
    print("=== CARREGOU main.py ===")

    page.title = "Mapeador CAN - Empilhadeiras (Mobile)"
    
    page.window_width = 950
    page.window_height = 700
    page.padding = 16

    def build_text_theme(text_color):
        return ft.TextTheme(
            body_large=ft.TextStyle(color=text_color),
            body_medium=ft.TextStyle(color=text_color),
            body_small=ft.TextStyle(color=text_color),
            display_large=ft.TextStyle(color=text_color),
            display_medium=ft.TextStyle(color=text_color),
            display_small=ft.TextStyle(color=text_color),
            headline_large=ft.TextStyle(color=text_color),
            headline_medium=ft.TextStyle(color=text_color),
            headline_small=ft.TextStyle(color=text_color),
            label_large=ft.TextStyle(color=text_color),
            label_medium=ft.TextStyle(color=text_color),
            label_small=ft.TextStyle(color=text_color),
            title_large=ft.TextStyle(color=text_color),
            title_medium=ft.TextStyle(color=text_color),
            title_small=ft.TextStyle(color=text_color),
        )

    def build_app_theme(
        background,
        surface,
        surface_alt,
        text_color,
        muted_text,
        primary,
        on_primary,
        outline,
        error,
        snackbar_bg,
        snackbar_text,
    ):
        return ft.Theme(
            use_material3=True,
            color_scheme=ft.ColorScheme(
                primary=primary,
                on_primary=on_primary,
                primary_container=surface_alt,
                on_primary_container=text_color,
                secondary=muted_text,
                on_secondary=background,
                surface=background,
                on_surface=text_color,
                on_surface_variant=muted_text,
                surface_container=surface,
                surface_container_lowest=surface,
                surface_container_low=surface,
                surface_container_high=surface_alt,
                surface_container_highest=surface_alt,
                outline=outline,
                outline_variant=surface_alt,
                error=error,
                on_error=on_primary,
                inverse_surface=snackbar_bg,
                on_inverse_surface=snackbar_text,
            ),
            scaffold_bgcolor=background,
            canvas_color=background,
            card_bgcolor=surface,
            hint_color=muted_text,
            divider_color=outline,
            text_theme=build_text_theme(text_color),
            primary_text_theme=build_text_theme(on_primary),
            card_theme=ft.CardTheme(color=surface),
            dialog_theme=ft.DialogTheme(
                bgcolor=surface,
                title_text_style=ft.TextStyle(color=text_color, weight=ft.FontWeight.BOLD),
                content_text_style=ft.TextStyle(color=text_color),
            ),
            dropdown_theme=ft.DropdownTheme(
                text_style=ft.TextStyle(color=text_color),
            ),
            snackbar_theme=ft.SnackBarTheme(
                bgcolor=snackbar_bg,
                content_text_style=ft.TextStyle(color=snackbar_text),
            ),
        )

    page.theme_mode = ft.ThemeMode.SYSTEM
    page.theme = build_app_theme(
        background="#F8FAFC",
        surface="#FFFFFF",
        surface_alt="#E2E8F0",
        text_color="#111827",
        muted_text="#475569",
        primary="#0F766E",
        on_primary="#FFFFFF",
        outline="#94A3B8",
        error="#B91C1C",
        snackbar_bg="#111827",
        snackbar_text="#FFFFFF",
    )
    page.dark_theme = build_app_theme(
        background="#121212",
        surface="#1E1E1E",
        surface_alt="#2A2A2A",
        text_color="#F5F5F5",
        muted_text="#C7C7C7",
        primary="#5EEAD4",
        on_primary="#062522",
        outline="#6B7280",
        error="#FCA5A5",
        snackbar_bg="#F5F5F5",
        snackbar_text="#121212",
    )
    page.bgcolor = ft.Colors.SURFACE

    field_label_style = ft.TextStyle(color=ft.Colors.ON_SURFACE_VARIANT)
    field_text_style = ft.TextStyle(color=ft.Colors.ON_SURFACE)

    def themed_field(control):
        control.color = ft.Colors.ON_SURFACE
        control.bgcolor = ft.Colors.SURFACE
        control.border = ft.InputBorder.OUTLINE
        control.border_color = ft.Colors.OUTLINE
        control.focused_border_color = ft.Colors.PRIMARY
        control.filled = True
        control.fill_color = ft.Colors.SURFACE_CONTAINER_LOWEST
        control.label_style = field_label_style
        control.hint_style = field_label_style
        control.text_style = field_text_style
        control.error_style = ft.TextStyle(color=ft.Colors.ERROR)
        if hasattr(control, "helper_style"):
            control.helper_style = field_label_style
        if hasattr(control, "cursor_color"):
            control.cursor_color = ft.Colors.PRIMARY
        if hasattr(control, "selection_color"):
            control.selection_color = ft.Colors.with_opacity(0.35, ft.Colors.PRIMARY)
        return control

    def app_text(value="", **kwargs):
        kwargs.setdefault("color", ft.Colors.ON_SURFACE)
        return ft.Text(value, **kwargs)

    #-------- Envio por email ---------#
    EMAIL_DESTINO = "engenharia@softrack.com.br"   # <-- TROQUE PELO SEU
    DOMINIO_OK = "@softrack.com.br"

    def get_user_email() -> str:
        return storage.get_user_email(page)

    def set_user_email(email: str):
        storage.set_user_email(email, page)

    def is_softrack_email(email: str) -> bool:
        email = (email or "").strip().lower()
        return email.endswith(DOMINIO_OK) and len(email) > len(DOMINIO_OK)

    def build_email(hist_items: list[dict], tecnico_email: str) -> tuple[str, str]:
        agora = datetime.now().strftime("%d/%m/%Y %H:%M")

        assunto = f"Mapeamento CAN - {tecnico_email} - {agora}"

        linhas = []
        linhas.append(f"Técnico (email): {tecnico_email}")
        linhas.append(f"Data/Hora do envio: {agora}")
        linhas.append(f"Qtd. mapeamentos: {len(hist_items)}")
        linhas.append("")
        linhas.append("========================================")
        linhas.append("MAPEAMENTOS")
        linhas.append("========================================")
        linhas.append("")

        for i, item in enumerate(hist_items, start=1):
            linhas.append(f"---------- MAPEAMENTO #{i} ----------")
            linhas.append(f"Data/Hora: {item.get('data_hora','')}")
            linhas.append(f"Fabricante: {item.get('fabricante','')}")
            linhas.append(f"Modelo: {item.get('modelo','')}")
            linhas.append(f"Ano: {item.get('ano','')}")
            linhas.append(f"Versão: {item.get('versao','')}")
            linhas.append("")
            linhas.append("String Final:")
            linhas.append(item.get("string_final",""))
            linhas.append("")
            linhas.append("----------------------------------------")
            linhas.append("")

        corpo = "\n".join(linhas)
        return assunto, corpo

    async def enviar_email_via_gmail(hist_items: list[dict], tecnico_email: str):
        assunto, corpo = build_email(hist_items, tecnico_email)

        params = {"subject": assunto, "body": corpo}
        mailto = f"mailto:{EMAIL_DESTINO}?{urllib.parse.urlencode(params, quote_via=urllib.parse.quote)}"

        await page.launch_url(mailto)

    #-------- Envio por email ---------#

    # ===== ESTADO =====
    saidas_geradas = {"Movimento": "", "Banco": "", "Hidráulico": ""}
    resumos = {
        "Movimento": core.Resumo(),
        "Banco": core.Resumo(),
        "Hidráulico": core.Resumo(),
    }
    modo_edicao = False
    saida_em_edicao = None  # str

    bits_selecionados = []  # ordem de seleção (max 4)

    SEM_PWM = "__NONE__"
    pwm_valores = [16, 255, 255, 16, 255]
    pwm_saida = [SEM_PWM] * 5

    # ===== AND/OR (novo) =====
    andor_flags = [1, 1, 1]  # 1=OR, 0=AND
    andor_dds = [None, None, None]  # refs dos 3 dropdowns AND/OR

        
    # ===== SNACKBAR GLOBAL =====
    

    def snack(msg: str):
        # remove snackbars antigos do overlay (se tiver)
        page.overlay[:] = [c for c in page.overlay if not isinstance(c, ft.SnackBar)]

        sb = ft.SnackBar(content=ft.Text(msg, color=ft.Colors.ON_INVERSE_SURFACE), open=True)
        page.overlay.append(sb)
        page.update()

    help_dialog_title = app_text("")
    help_dialog_body = app_text("", selectable=True)
    dlg_help = ft.AlertDialog(
        modal=True,
        title=help_dialog_title,
        content=ft.Container(width=560, content=help_dialog_body),
        actions=[],
    )

    def fechar_ajuda(e=None):
        dlg_help.open = False
        page.update()

    dlg_help.actions = [ft.TextButton("Fechar", on_click=fechar_ajuda)]
    page.overlay.append(dlg_help)

    def abrir_ajuda(titulo: str, texto: str):
        help_dialog_title.value = titulo
        help_dialog_body.value = texto
        dlg_help.content.width = (page.width * 0.92) if page.width else 560
        dlg_help.open = True
        page.update()

    def badge_ajuda(titulo: str, texto: str):
        return ft.Container(
            width=28,
            height=28,
            alignment=ft.Alignment(0, 0),
            bgcolor=ft.Colors.AMBER_700,
            border=ft.border.all(2, ft.Colors.AMBER_200),
            border_radius=999,
            shadow=ft.BoxShadow(
                blur_radius=10,
                color=ft.Colors.with_opacity(0.25, ft.Colors.BLACK),
                offset=ft.Offset(0, 2),
            ),
            tooltip="Toque para ver ajuda",
            ink=True,
            on_click=lambda e, t=titulo, m=texto: abrir_ajuda(t, m),
            content=ft.Text(
                "!",
                size=16,
                weight=ft.FontWeight.BOLD,
                color=ft.Colors.WHITE,
            ),
        )

    def secao_com_ajuda(titulo_control: ft.Control, titulo: str, texto: str):
        return ft.Row(
            [titulo_control, ft.Container(expand=True), badge_ajuda(titulo, texto)],
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    #--------Dialog Login-----------------
    dlg_login = ft.AlertDialog(modal=True, title=app_text("Login Softrack"))
    txt_email_login = themed_field(
        ft.TextField(label="Email corporativo", hint_text="nome@softrack.com.br")
    )

    def fechar_login(e=None):
        dlg_login.open = False
        page.update()

    def confirmar_login(e=None):
        email = (txt_email_login.value or "").strip()
        if not is_softrack_email(email):
            snack("Use um email @softrack.com.br")
            return
        set_user_email(email)
        fechar_login()
        snack("Login realizado.")

    dlg_login.content = ft.Column([txt_email_login], tight=True)
    dlg_login.actions = [
        ft.TextButton("Cancelar", on_click=fechar_login),
        ft.ElevatedButton("Entrar", on_click=confirmar_login),
    ]

    page.overlay.append(dlg_login)

    def pedir_login():
        txt_email_login.value = get_user_email()
        dlg_login.open = True
        page.update()


    # ===== DIALOG DO HISTÓRICO (cria 1x) =====
    hist_list = ft.ListView(spacing=6, height=360, width=520)

    dlg_hist = ft.AlertDialog(
        modal=True,
        title=app_text("Histórico (últimos 20)"),
        content=ft.Container(
            width=520,
            height=360,
            content=hist_list,
        ),
        actions=[],
    )

    # MUITO IMPORTANTE: colocar no overlay
    page.overlay.append(dlg_hist)

    async def ir_para_config():
        # volta pro topo do ListView (na sua versão scroll_to é async)
        if root_ref.current:
            try:
                await root_ref.current.scroll_to(offset=0, duration=300)
            except TypeError:
                await root_ref.current.scroll_to(offset=0)


    def confirm(titulo: str, texto: str, on_yes):
        def close(dlg, yes: bool):
            dlg.open = False
            page.update()
            if yes:
                on_yes()

        dlg = ft.AlertDialog(
            modal=True,
            title=app_text(titulo),
            content=app_text(texto),
            actions=[
                ft.TextButton("Não", on_click=lambda e: close(dlg, False)),
                ft.TextButton("Sim", on_click=lambda e: close(dlg, True)),
            ],
        )
        page.dialog = dlg
        dlg.open = True
        page.update()

    def status_text(nome):
        return "MAPEADO" if saidas_geradas[nome].strip() else "NÃO MAPEADO"

    def lock_saida_radio(nome_saida: str) -> bool:
        # bloqueia se já mapeado e não está em edição daquela saída
        if modo_edicao and saida_em_edicao == nome_saida:
            return False
        return bool(saidas_geradas[nome_saida].strip())

    def reset_bits_ui():
        nonlocal bits_selecionados
        bits_selecionados = []
        for c in bit_checks:
            c.value = False
        page.update()

    # ===== CAMPOS =====
    FABRICANTES_PREDEFINIDOS = [
        "Mitsubishi",
        "JUNGHEINRICH",
        "BOBCAT",
        "Heli",
        "Clark",
        "Hyster",
    ]

    fab = themed_field(
        ft.Dropdown(
            label="Fabricante",
            value="",  # padrao de carregamento esta vazio para diminuir chances de erros.
            width=260,
            options=[ft.dropdown.Option(nome) for nome in FABRICANTES_PREDEFINIDOS],
        )
    )
    fab_custom = themed_field(
        ft.TextField(
            label="Fabricante customizado",
            hint_text="Digite o fabricante",
            visible=False,
            width=260,
        )
    )
    fab_mode = ft.SegmentedButton(
        segments=[
            ft.Segment(value="lista", label=app_text("Lista")),
            ft.Segment(value="customizado", label=app_text("Customizado")),
        ],
        selected=["lista"],
        show_selected_icon=False,
        allow_multiple_selection=False,
        width=260,
    )

    def get_fabricante() -> str:
        if "customizado" in fab_mode.selected:
            return (fab_custom.value or "").strip()
        return (fab.value or "").strip()

    def set_fabricante_mode(mode: str, preservar_valor: bool = True):
        fab_mode.selected = [mode]

        if mode == "customizado":
            if preservar_valor and not (fab_custom.value or "").strip():
                fab_custom.value = (fab.value or "").strip()
            fab.visible = False
            fab_custom.visible = True
        else:
            valor_custom = (fab_custom.value or "").strip()
            if preservar_valor and not (fab.value or "").strip() and valor_custom in FABRICANTES_PREDEFINIDOS:
                fab.value = valor_custom
            fab.visible = True
            fab_custom.visible = False

    def on_fabricante_mode_change(e):
        modo = "customizado" if "customizado" in (e.control.selected or []) else "lista"
        set_fabricante_mode(modo)
        page.update()

    fab_mode.on_change = on_fabricante_mode_change
    set_fabricante_mode("lista", preservar_valor=False)

    modelo = themed_field(ft.TextField(label="Modelo"))
    ano = themed_field(ft.TextField(label="Ano", keyboard_type=ft.KeyboardType.NUMBER, width=140))

    # Defeni os valores visivel na velocidade CAN
    vel = themed_field(
        ft.Dropdown(
            label="Velocidade CAN",
            value="800",  # padrao
            width=200,
            options=[
                ft.dropdown.Option(key="100", text="100 Kbps"),
                ft.dropdown.Option(key="125", text="125 Kbps"),
                ft.dropdown.Option(key="250", text="250 Kbps"),
                ft.dropdown.Option(key="500", text="500 Kbps"),
                ft.dropdown.Option(key="800", text="800 Kbps"),
                ft.dropdown.Option(key="1000", text="1000 Kbps"),
            ],
        )
    )

    id_base = themed_field(ft.TextField(label="ID Base (HEX)", hint_text="ex: 0x120", width=180))
    vals_hex = themed_field(ft.TextField(label="Valores HEX", hint_text="ex: 01 02 0A FF"))

    versao = ft.RadioGroup(
        value="normal",
        content=ft.Row(
            [
                ft.Radio(value="normal", label="Normal"),
                ft.Radio(value="adaptavel", label="Adaptável"),
            ],
            wrap=False,
            scroll=ft.ScrollMode.AUTO,
        ),
    )

    tipo_logica = ft.RadioGroup(
        value=str(core.TIPO_DIF_ZERO),
        content=ft.Row(
            [
                ft.Radio(value=str(core.TIPO_DIF_ZERO), label="Dif. Zero"),
                ft.Radio(value=str(core.TIPO_IGUAL_VALOR), label="Igual Valor"),
                ft.Radio(value=str(core.TIPO_HORIMETRO), label="Horímetro"),
            ],
            wrap=False,
            scroll=ft.ScrollMode.AUTO,
        ),
    )

    saida_rg = ft.RadioGroup(
        value="",
        content=ft.Row([], wrap=False, scroll=ft.ScrollMode.AUTO),
    )

    def on_saida_change(e):
        v = saida_rg.value

        # se NÃO está em edição e a saída já está mapeada, bloqueia
        if not modo_edicao and v and lock_saida_radio(v):
            saida_rg.value = ""   # desfaz a seleção
            page.update()
            snack("Essa saída já está mapeada. Use 'Editar' para alterar.")

    saida_rg.on_change = on_saida_change

    # ===== BITS (0-7) com regra max 4 =====
    bit_checks = [ft.Checkbox(value=False) for _ in range(8)]  # ✅ sem label (número vai em cima)

    def on_bit_toggle(e: ft.ControlEvent, idx: int):
        nonlocal bits_selecionados
        if bit_checks[idx].value:
            if idx not in bits_selecionados:
                bits_selecionados.append(idx)
            if len(bits_selecionados) > 4:
                removido = bits_selecionados.pop(0)
                bit_checks[removido].value = False
        else:
            if idx in bits_selecionados:
                bits_selecionados.remove(idx)
        page.update()

    for i in range(8):
        bit_checks[i].on_change = lambda e, i=i: on_bit_toggle(e, i)

    # ✅ cria os “botões” com número em cima e checkbox embaixo
    bit_widgets = []
    for i in range(8):
        bit_widgets.append(
            ft.Container(
                padding=0,
                content=ft.Column(
                    [
                        app_text(str(i), size=12),
                        bit_checks[i],
                    ],
                    spacing=0,
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                ),
            )
        )

    # ✅ Bits em linha, e no celular quebra linha se precisar
    bits_row = ft.Row(
        bit_widgets,
        wrap=True,     # melhor pra caber no celular
        spacing=8,
    )


    # ===== PWM UI (toggle + impedir repetição) =====
    pwm_section = ft.Column(visible=False)

    PWM_LAYOUT_NORMAL = {
        "S1": "Movimento",
        "S2": "S2",
        "S3": "Banco",
        "S4": "Hidráulico",
        "S5": "S5",
    }
    PWM_LAYOUT_ADAPTAVEL = {
        "S1": "S1",
        "S2": "Banco",
        "S3": "Banco",
        "S4": "Hidráulico",
        "S5": "Movimento",
    }

    def get_pwm_layout_labels() -> dict[str, str]:
        if versao.value == "adaptavel":
            return PWM_LAYOUT_ADAPTAVEL
        return PWM_LAYOUT_NORMAL

    def formatar_pwm_saida(saida: str) -> str:
        descricao = get_pwm_layout_labels().get(saida, saida)
        return saida if descricao == saida else f"{saida} = {descricao}"

    def atualizar_pwm_disponiveis():
        usados = {s for s in pwm_saida if s != SEM_PWM}
        pwm_section.controls.clear()

        for i in range(5):
            slot_padrao = f"S{i+1}"
            opts = [ft.dropdown.Option(key=SEM_PWM, text="Default")]
            for s in core.SAIDAS_PWM:
                if s not in usados or pwm_saida[i] == s:
                    opts.append(ft.dropdown.Option(key=s, text=formatar_pwm_saida(s)))

            dd_saida = themed_field(
                ft.Dropdown(
                    label=f"PWM {i+1} → Saída",
                    value=pwm_saida[i],
                    options=opts,
                    helper_text=f"Padrão: {formatar_pwm_saida(slot_padrao)}",
                    width=220,
                )
            )

            dd_val = themed_field(
                ft.Dropdown(
                    label="Valor",
                    value=str(pwm_valores[i]),
                    options=[ft.dropdown.Option(str(v)) for v in core.VALORES_PWM],
                    width=160,
                )
            )

            def on_change_saida(e, idx=i):
                pwm_saida[idx] = e.control.value
                atualizar_pwm_disponiveis()
                page.update()

            def on_change_val(e, idx=i):
                pwm_valores[idx] = int(e.control.value)
                page.update()

            dd_saida.on_change = on_change_saida
            dd_val.on_change = on_change_val

            pwm_section.controls.append(ft.Row([dd_saida, dd_val], wrap=True))

    def toggle_pwm(e):
        pwm_section.visible = not pwm_section.visible
        if pwm_section.visible:
            for i in range(5):
                pwm_saida[i] = SEM_PWM
            atualizar_pwm_disponiveis()
        page.update()

    btn_pwm_toggle = ft.ElevatedButton("▼ Configuração PWM", on_click=toggle_pwm)

    def on_versao_change(e):
        if pwm_section.visible:
            atualizar_pwm_disponiveis()
            page.update()

    versao.on_change = on_versao_change

    # ===== AND/OR UI (toggle) =====
    andor_section = ft.Column(visible=False)

    def atualizar_andor_ui():
        andor_section.controls.clear()

        def make_dd(label, idx):
            dd = themed_field(
                ft.Dropdown(
                    label=label,
                    value="OR" if andor_flags[idx] == 1 else "AND",
                    options=[ft.dropdown.Option("OR"), ft.dropdown.Option("AND")],
                    width=160,
                )
            )
            andor_dds[idx] = dd
            dd.on_change = lambda e, i=idx: on_andor_change(e, i)
            return dd

        

        andor_section.controls.append(
            ft.Row(
                [
                    make_dd("Entre Bit 1 e Bit 2", 0),
                    make_dd("Entre Bit 2 e Bit 3", 1),
                    make_dd("Entre Bit 3 e Bit 4", 2),
                ],
                wrap=True,
            )
        )

    def on_andor_change(e, idx: int):
        val = (e.control.value or "").strip().upper()
        andor_flags[idx] = 0 if val == "AND" else 1

        print("APP mudou AND/OR:", idx, val, "=>", andor_flags)

        page.update()


    def toggle_andor(e):
        andor_section.visible = not andor_section.visible
        if andor_section.visible:
            atualizar_andor_ui()
        else:
            andor_dds[:] = [None, None, None]
        page.update()

    def sync_andor_from_ui():
        if not andor_section.visible:
            return

        # Lê diretamente os valores atuais dos dropdowns (mesmo se o usuário não mexeu neles)
        for i in range(3):
            dd = andor_dds[i]
            if dd is None:
                continue
            val = (dd.value or "").strip().upper()
            andor_flags[i] = 0 if val == "AND" else 1

        print("SYNC andor_flags agora:", andor_flags)


    btn_andor_toggle = ft.ElevatedButton("▼ Configuração AND/OR", on_click=toggle_andor)

    def aplicar_andor_salvo(flags=None, visible=False):
        valores = list(flags or [1, 1, 1])[:3]
        while len(valores) < 3:
            valores.append(1)

        andor_flags[:] = [1 if int(v) == 1 else 0 for v in valores]
        andor_section.visible = visible

        if visible:
            atualizar_andor_ui()
        else:
            andor_dds[:] = [None, None, None]


    # ===== RESUMO =====
    def resumo_card(nome: str):
        r = resumos[nome]

        # ✅ handler async aqui (fora da lista de widgets)
        async def on_editar(e, n=nome):
            await ativar_edicao(n)

        return ft.Card(
            content=ft.Container(
                padding=12,
                content=ft.Column(
                    [
                        ft.Row(
                            [
                                app_text(nome, weight=ft.FontWeight.BOLD),
                                ft.Container(expand=True),
                                ft.OutlinedButton(
                                    "Editar",
                                    on_click=on_editar,   # ✅ usa a função async
                                ),
                            ]
                        ),
                        app_text(f"ID = {r.id_hex}"),
                        app_text(f"Bits = {r.bits_txt}"),
                        app_text(f"Valores = {r.vals_txt}"),
                        app_text(f"Lógica = {r.log_txt}"),
                        app_text(f"AND/OR = {getattr(r, 'andor_txt', '-') }"),
                    ],
                    tight=True,
                ),
            )
        )


    resumo_col = ft.Column()

    # ===== STATUS (com cor) =====
    status_mov = app_text("")
    status_ban = app_text("")
    status_hid = app_text("")

    def _set_status(lbl: ft.Text, nome_saida: str):
        ok = bool(saidas_geradas[nome_saida].strip())
        lbl.value = f"{nome_saida}: {'MAPEADO' if ok else 'NÃO MAPEADO'}"
        lbl.color = ft.Colors.GREEN_ACCENT_700 if ok else ft.Colors.RED_ACCENT_700

    def refresh_status():
        _set_status(status_mov, "Movimento")
        _set_status(status_ban, "Banco")
        _set_status(status_hid, "Hidráulico")

    # ===== SAÍDA RADIOS com bloqueio =====
    def refresh_saida_radios():
        nonlocal modo_edicao, saida_em_edicao

        # durante edição: só a saída em edição fica habilitada
        if modo_edicao and saida_em_edicao:
            mov_disabled = saida_em_edicao != "Movimento"
            ban_disabled = saida_em_edicao != "Banco"
            hid_disabled = saida_em_edicao != "Hidráulico"
        else:
            mov_disabled = lock_saida_radio("Movimento")
            ban_disabled = lock_saida_radio("Banco")
            hid_disabled = lock_saida_radio("Hidráulico")

        versao.disabled = modo_edicao  # trava versão na edição

        saida_rg.content = ft.Row(
            [
                ft.Radio(value="Movimento", label="Movimento", disabled=mov_disabled),
                ft.Radio(value="Banco", label="Banco", disabled=ban_disabled),
                ft.Radio(value="Hidráulico", label="Hidráulico", disabled=hid_disabled),
            ],
            wrap=False,
            scroll=ft.ScrollMode.AUTO,
        )

        page.update()

    # ===== EDIÇÃO =====
    btn_add_saida = ft.ElevatedButton("Adicionar Saída")

    def carregar_saida_para_edicao(nome_saida: str):        
        nonlocal bits_selecionados

        linha = saidas_geradas.get(nome_saida, "")
        if not linha:
            return

        base_id, pwm, var_bit, var_log, cmp, bits, refs, logs = core.parse_linha_para_edicao(linha)

        id_base.value = f"0x{base_id:03X}"

        # limpa bits (lista + UI)
        reset_bits_ui()
        aplicar_andor_salvo()

        if var_log == 1:
            # horímetro
            tipo_logica.value = str(core.TIPO_HORIMETRO)
            bit_checks[var_bit].value = True
            bits_selecionados = [var_bit]
        else:
            # lógica normal
            bits_edicao = core.extrair_bits_para_edicao(bits)

            for b in bits_edicao:
                bit_checks[b].value = True
            bits_selecionados = list(bits_edicao)
            aplicar_andor_salvo(logs, visible=len(bits_selecionados) > 1)

            if cmp == 1:
                tipo_logica.value = str(core.TIPO_IGUAL_VALOR)
            else:
                tipo_logica.value = str(core.TIPO_DIF_ZERO)

        vals_hex.value = " ".join([f"{r:02X}" for r in refs])

        page.update()

    # ===== LISTVIEW REF + ÍNDICE DA CONFIG PARA SCROLL =====
    root_ref = ft.Ref[ft.ListView]()
    

    async def ativar_edicao(nome_saida: str):
        nonlocal modo_edicao, saida_em_edicao

        if not saidas_geradas.get(nome_saida, "").strip():
            snack("Essa saída ainda não foi mapeada.")
            return

        modo_edicao = True
        saida_em_edicao = nome_saida

        versao.disabled = True
        saida_rg.value = nome_saida  # fixa rádio na saída selecionada

        carregar_saida_para_edicao(nome_saida)

        btn_add_saida.text = "Adicionar Edição"

        refresh_saida_radios()
        refresh_resumo()
        
        page.update()
        await ir_para_config()

    def refresh_resumo():
        resumo_col.controls = [
            resumo_card("Movimento"),
            resumo_card("Banco"),
            resumo_card("Hidráulico"),
        ]
        refresh_status()
        refresh_saida_radios()
        page.update()

    # ===== STRING FINAL + COPIAR EMBAIXO =====
    txt_saida = themed_field(
        ft.TextField(label="String Final", multiline=True, min_lines=5, read_only=True)
    )

    btn_copiar_final = ft.OutlinedButton("Copiar String", visible=False)

    def copiar_final(e):
        texto = (txt_saida.value or "").strip()
        if not texto:
            return snack("Nenhuma string gerada.")
        page.set_clipboard(texto)
        snack("String copiada para a área de transferência.")

    btn_copiar_final.on_click = copiar_final

    # ===== AÇÕES =====
    def limpar_tudo(e=None):
        nonlocal saidas_geradas, resumos, modo_edicao, saida_em_edicao, pwm_saida, pwm_valores

        fab.value = ""
        fab_custom.value = ""
        set_fabricante_mode("lista", preservar_valor=False)
        modelo.value = ""
        ano.value = ""

        pwm_valores = [16, 255, 255, 16, 255]
        pwm_saida = [SEM_PWM] * 5
        pwm_section.visible = False

        aplicar_andor_salvo()


        reset_bits_ui()

        id_base.value = ""
        vals_hex.value = ""
        tipo_logica.value = str(core.TIPO_DIF_ZERO)
        vel.value = "800"
        saida_rg.value = ""

        saidas_geradas = {"Movimento": "", "Banco": "", "Hidráulico": ""}
        resumos = {
            "Movimento": core.Resumo(),
            "Banco": core.Resumo(),
            "Hidráulico": core.Resumo(),
        }
        modo_edicao = False
        saida_em_edicao = None
        btn_add_saida.text = "Adicionar Saída"

        txt_saida.value = ""
        btn_copiar_final.visible = False
        refresh_resumo()
        snack("Tudo limpo.")

    def add_saida(e):
        nonlocal saidas_geradas, resumos, modo_edicao, saida_em_edicao
        # 1) precisa escolher a saída
        if not saida_rg.value:
            return snack("Selecione a saída antes de adicionar.")

        # 2) precisa informar o ID Base
        if not (id_base.value or "").strip():
            return snack("Informe o ID do pacote (ID Base) antes de adicionar.")

        # 3) precisa selecionar pelo menos 1 bit
        if len(bits_selecionados) == 0:
            return snack("Selecione pelo menos 1 bit para adicionar a saída.")

        try:
            if not saida_rg.value:
                return snack("Selecione a saída antes de adicionar.")

            fabricante_atual = get_fabricante()
            v = int(vel.value)
            tipo = int(tipo_logica.value)
            sync_andor_from_ui()
            
            print("APP vai enviar andor_flags:", andor_flags)
            saidas_geradas, resumo = core.gerar_saida_individual(
                saidas_geradas=saidas_geradas,
                fab=fabricante_atual,
                modelo=modelo.value,
                ano=ano.value,
                vel=v,
                base_id_hex=id_base.value,
                tipo_logica=tipo,
                bits_selecionados=list(bits_selecionados),
                refs_hex_txt=vals_hex.value,
                saida_nome=saida_rg.value,
                modo_edicao=modo_edicao,
                andor_flags=list(andor_flags),
            )

            resumos[saida_rg.value] = resumo

            modo_edicao = False
            saida_em_edicao = None
            btn_add_saida.text = "Adicionar Saída"
            versao.disabled = False

            # limpa campos após adicionar (como você pediu)
            saida_rg.value = ""
            id_base.value = ""
            vals_hex.value = ""
            tipo_logica.value = str(core.TIPO_DIF_ZERO)
            reset_bits_ui()
            # volta AND/OR pro padrão e fecha a seção
            aplicar_andor_salvo()

            refresh_resumo()
            snack("Saída adicionada com sucesso.")
        except Exception as ex:
            snack(str(ex))

    btn_add_saida.on_click = add_saida

    def gerar_final(e):
        # obrigatórios: fabricante, modelo, ano
        fabricante_atual = get_fabricante()

        if not fabricante_atual:
            return snack("Informe o Fabricante.")
        if not (modelo.value or "").strip():
            return snack("Informe o Modelo / Tipo de máquina.")
        if not (ano.value or "").strip():
            return snack("Informe o Ano.")
        # se não tem nenhuma saída adicionada ainda, não dá pra gerar string final
        if not any((saidas_geradas[k] or "").strip() for k in saidas_geradas):
            return snack("Adicione pelo menos uma saída antes de gerar a string final.")
        
        def do_generate():
            try:
                v = int(vel.value)
                versao_normal = versao.value == "normal"
                versao_txt, texto = core.gerar_string_final(
                    saidas_geradas=saidas_geradas,
                    fab=fabricante_atual,
                    modelo=modelo.value,
                    ano=ano.value,
                    vel=v,
                    versao_normal=versao_normal,
                    pwm_saida=pwm_saida,
                    pwm_valores=pwm_valores,
                )

                txt_saida.value = texto
                btn_copiar_final.visible = True
                page.update()

                storage.append_history(
                    page,
                    fab=fabricante_atual,
                    modelo=modelo.value,
                    ano=ano.value,
                    versao=versao_txt,
                    string_final=texto,
                )

                snack("String gerada e salva no histórico.")
            except Exception as ex:
                snack(str(ex))

        if not core.mapeamento_completo(saidas_geradas):
            confirm(
                "Mapeamento incompleto",
                "Você ainda não tem o mapeamento completo.\nDeseja gerar somente essa saída?",
                on_yes=do_generate,
            )
        else:
            do_generate()
    
    selected_idx = set()
    hist_cache = []  # lista exibida no dialog (ordem igual ao que aparece)   
    #----- Enviar selecionados -------------
    async def enviar_selecionados(e=None):
        print("CLIQUEI EM ENVIAR")
        print("selected_idx:", selected_idx)

        if not selected_idx:
            snack("Selecione pelo menos 1 mapeamento.")
            return

        tecnico_email = get_user_email()  # (ou storage.get_user_email(page), dependendo do que você ajustou)
        if not tecnico_email:
            pedir_login()
            return

        itens = [hist_cache[i] for i in sorted(selected_idx) if i < len(hist_cache)]

        snack("Abrindo Gmail...")
        await enviar_email_via_gmail(itens, tecnico_email)

    # ===== UI LAYOUT =====
    

    def fechar_hist(ev=None):
        dlg_hist.open = False
        page.update()

    dlg_hist.actions = [ft.TextButton("Fechar", on_click=fechar_hist),
                        ft.ElevatedButton("Enviar selecionados", on_click=enviar_selecionados),]

    #---- Abrir historico-------
    
    def abrir_historico(e):
        print("Cliquei em Histórico!")

        try:
            hist = [x for x in (storage.load_history(page) or []) if x.get("__type__") != "__config__"]
            if not hist:
                snack("Nenhum histórico encontrado ainda.")
                return

            # vamos exibir os últimos 20, do mais novo pro mais antigo
            nonlocal_hist = hist[-20:][::-1]   # lista que aparece na tela

            # atualiza cache e seleção
            selected_idx.clear()
            hist_cache.clear()
            hist_cache.extend(nonlocal_hist)

            hist_list.controls.clear()

            for i, item in enumerate(hist_cache):
                cb = ft.Checkbox(value=False)

                def on_cb_change(ev, idx=i):
                    if ev.control.value:
                        selected_idx.add(idx)
                    else:
                        selected_idx.discard(idx)

                cb.on_change = on_cb_change

                header = f"{item.get('data_hora','')} - {item.get('fabricante','')} {item.get('modelo','')} {item.get('ano','')} ({item.get('versao','')})"

                # visual mais limpo: header + string abaixo + divisor
                block = ft.Column(
                    [
                        ft.Row([cb, app_text(header, selectable=True)], wrap=True),
                        app_text(item.get("string_final", ""), selectable=True),
                        ft.Divider(height=12),
                    ],
                    tight=True,
                    spacing=6,
                )

                hist_list.controls.append(block)

            # ajusta tamanho do dialog pro mobile/pc
            dlg_hist.content.width = (page.width * 0.95) if page.width else 520
            dlg_hist.content.height = (page.height * 0.75) if page.height else 360

            dlg_hist.open = True
            page.update()

        except Exception as ex:
            import traceback
            traceback.print_exc()
            snack(f"Erro ao abrir histórico: {ex}")
    
    
    top_actions = ft.Row(
        [
            ft.ElevatedButton("Limpar", on_click=limpar_tudo),
            ft.OutlinedButton("Histórico", on_click=abrir_historico),
        ],
        wrap=True,
    )

    mapping_actions = ft.Row([btn_add_saida], wrap=True)

    status_row = ft.Row([status_mov, status_ban, status_hid], wrap=True)

    # ✅ LISTVIEW
    root = ft.ListView(ref=root_ref, expand=True, spacing=12, padding=0)
    page.scroll = None  # deixa o scroll ser controlado pelo ListView

    titulo_ident = app_text("Identificação da Máquina", size=18, weight=ft.FontWeight.BOLD)
    titulo_versao = app_text("Versão do Mapeamento", weight=ft.FontWeight.BOLD)
    titulo_config = app_text("Configuração do Mapeamento", size=18, weight=ft.FontWeight.BOLD)
    titulo_bits = app_text("Bits (máx 4)", weight=ft.FontWeight.BOLD)
    titulo_log = app_text("Lógica", weight=ft.FontWeight.BOLD)
    titulo_saida = app_text("Saída", weight=ft.FontWeight.BOLD)
    titulo_status = app_text("Status do Mapeamento", weight=ft.FontWeight.BOLD)
    titulo_resumo = app_text("Resumo do Mapeamento", weight=ft.FontWeight.BOLD)

    ajuda_ident = (
        "Preencha aqui os dados básicos da máquina antes de começar o mapeamento.\n\n"
        "Como usar:\n"
        "1. Escolha o fabricante na lista ou use a aba 'Customizado' para digitar manualmente.\n"
        "2. Digite o modelo.\n"
        "3. Digite o ano.\n\n"
        "Esses dados vão aparecer na string final e no histórico."
    )
    ajuda_versao = (
        "Aqui você escolhe a versão do mapeamento e também acessa o histórico.\n\n"
        "Como usar:\n"
        "1. Escolha 'Normal' ou 'Adaptável'.\n"
        "2. Faça os mapeamentos das saídas.\n"
        "3. Gere a string final.\n"
        "4. Toque em 'Histórico' para ver os mapeamentos salvos.\n"
        "5. No histórico, marque os itens desejados e toque em 'Enviar selecionados'.\n\n"
        "O app abre o e-mail com os dados prontos para envio à engenharia."
    )
    ajuda_config = (
        "Esta é a parte principal do mapeamento.\n\n"
        "Como usar nesta ordem:\n"
        "1. Escolha a velocidade CAN.\n"
        "2. Informe o ID Base do pacote.\n"
        "3. Seleção de Bits:\n"
        "   Escolha até 4 bits que representam a função desejada.\n"
        "   Exemplo: Bit 1, Bit 3, Bit 5 e Bit 7.\n"
        "4. Valores HEX (importante):\n"
        "   Os valores devem seguir exatamente a mesma ordem dos bits selecionados.\n"
        "   Exemplo prático:\n"
        "   Bits selecionados: 1, 3, 5, 7\n"
        "   Valores digitados: FF 00 AA 10\n"
        "   O sistema entende assim:\n"
        "   Bit 1 = FF\n"
        "   Bit 3 = 00\n"
        "   Bit 5 = AA\n"
        "   Bit 7 = 10\n"
        "   Regra simples:\n"
        "   1º valor = 1º bit\n"
        "   2º valor = 2º bit\n"
        "   3º valor = 3º bit\n"
        "   4º valor = 4º bit\n"
        "5. Escolha a lógica:\n"
        "   - Dif. Zero: considera ativo quando o valor lido for diferente do valor de referência. Se nenhum valor for informado, o padrão será 0.\n"
        "   - Igual Valor: considera ativo quando o valor lido for exatamente igual ao valor informado. Se nenhum valor for informado, o padrão será 0.\n"
        "   - Horímetro: use quando a leitura for de horímetro. Nessa opção, o app trabalha com o bit usado para essa função.\n"
        "6. Escolha a saída correspondente.\n"
        "7. Toque em 'Adicionar Saída'.\n\n"
        "Depois disso, o app envia esse mapeamento para o resumo e limpa esta área para a próxima saída."
    )
    ajuda_pwm = (
        "Use esta área apenas se precisar alterar o PWM padrão da versão escolhida.\n\n"
        "Como usar:\n"
        "- 'Default' mantém o comportamento padrão daquela posição.\n"
        "- A linha 'Padrão:' mostra onde cada PWM atua na versão atual.\n"
        "- Escolha outra saída somente se quiser trocar o PWM de lugar.\n"
        "- O campo 'Valor' define o PWM aplicado naquela posição."
    )
    ajuda_andor = (
        "Use esta área quando a saída depender da combinação de mais de um bit.\n\n"
        "Como usar:\n"
        "- OR: basta um dos bits atender a condição.\n"
        "- AND: os bits precisam atender juntos.\n\n"
        "Se você estiver usando apenas 1 bit, normalmente não precisa mexer aqui."
    )
    ajuda_status = (
        "Este quadro mostra rapidamente o andamento do trabalho.\n\n"
        "Como ler:\n"
        "- MAPEADO: essa saída já foi adicionada.\n"
        "- NÃO MAPEADO: essa saída ainda falta.\n\n"
        "Use este status para saber o que ainda precisa mapear antes de gerar a string final."
    )
    ajuda_resumo = (
        "Aqui fica o resumo do que já foi salvo para cada saída.\n\n"
        "Você pode conferir:\n"
        "- ID\n"
        "- Bits\n"
        "- Valores\n"
        "- Lógica\n"
        "- AND/OR\n\n"
        "Se precisar corrigir algo, toque em 'Editar' no card da saída desejada."
    )

    controls = [
        secao_com_ajuda(titulo_ident, "Identificação da Máquina", ajuda_ident),
        ft.Row([fab_mode], wrap=True),
        ft.Row([fab, fab_custom, modelo, ano], wrap=True, vertical_alignment=ft.CrossAxisAlignment.START),
        secao_com_ajuda(titulo_versao, "Versão do Mapeamento e Histórico", ajuda_versao),
        versao,
        top_actions,
        ft.Divider(),

        # ✅ este é o ponto que a tela deve voltar quando clicar em EDITAR
        secao_com_ajuda(titulo_config, "Configuração do Mapeamento", ajuda_config),
        ft.Row([vel, id_base], wrap=True),
        titulo_bits,
        bits_row,
        vals_hex,
        titulo_log,
        tipo_logica,
        titulo_saida,
        saida_rg,

        ft.Divider(),
        ft.Row(
            [btn_pwm_toggle, ft.Container(expand=True), badge_ajuda("Configuração PWM", ajuda_pwm)],
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        pwm_section,

        ft.Divider(),
        ft.Row(
            [btn_andor_toggle, ft.Container(expand=True), badge_ajuda("Configuração AND/OR", ajuda_andor)],
            spacing=8,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        andor_section,

        ft.Divider(),
        mapping_actions,

        ft.Divider(),
        secao_com_ajuda(titulo_status, "Status do Mapeamento", ajuda_status),
        status_row,

        ft.Divider(),
        secao_com_ajuda(titulo_resumo, "Resumo do Mapeamento", ajuda_resumo),
        resumo_col,

        # botão gerar final abaixo do resumo
        ft.ElevatedButton("Gerar String Final", on_click=gerar_final),

        ft.Divider(),
        txt_saida,

        # copiar abaixo da string
        btn_copiar_final,
    ]

    # define índice da config (para scroll_to)
    

    root.controls = controls

    page.add(root)

    refresh_saida_radios()
    atualizar_pwm_disponiveis()
    refresh_resumo()


ft.run(main)
