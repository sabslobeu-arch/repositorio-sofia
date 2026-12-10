import re 
from collections import Counter
import os
import pandas
import pandas as pd 
from nicegui import ui
import urllib.request 
import json
import io
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Image as RLImage, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from datetime import datetime
from zoneinfo import ZoneInfo

# --- FUNÇÃO DE EXPORTAÇÃO INTELIGENTE (Guilhotina Absoluta) ---
def exportar_resultados():
    import pandas as pd
    import numpy as np
    
    # 1. Carrega os resultados
    df = pd.DataFrame(resultados_encontrados)

    # 1. BLOQUEIO DUPLO (por nome da coluna E por conteúdo sensível/links/PDFs)
    termos_proibidos = [
        'arquivo', 'pdf', 'link', 'url', 'drive', 'caminho', 'path',
        'caae', 'termo', 'embargo', 'observa'
    ]

    colunas_para_apagar = []
    for col in df.columns:
        nome_min = str(col).lower()
        # Verifica se o nome da coluna tem algum termo proibido
        if any(termo in nome_min for termo in termos_proibidos):
            colunas_para_apagar.append(col)
            continue

        # Verifica se os valores da coluna contêm links (http) ou nomes de arquivo (.pdf)
        valores_str = df[col].astype(str).str.lower()
        if valores_str.str.contains(r'https?://|\.pdf\b', regex=True, na=False).any():
            colunas_para_apagar.append(col)

    df.drop(columns=colunas_para_apagar, inplace=True)

    # Substitui espaços em branco vazios por "Nulo"
    df.replace(r'^\s*$', np.nan, regex=True, inplace=True)

    # 2. COLUNAS DINÂMICAS: Exclui colunas vazias nesta busca
    df.dropna(axis=1, how='all', inplace=True)

    # 3. COLUNAS UNIVERSAIS
    colunas_base = ['TITULO', 'AUTORES', 'ANO', 'TIPO DE DOCUMENTO', 'INSTITUICAO', 'PALAVRAS-CHAVE']
    base_presentes = [col for col in colunas_base if col in df.columns]
    colunas_especificas = [col for col in df.columns if col not in colunas_base]

    df_limpo = df[base_presentes + colunas_especificas].copy()

    # 4. ORGANIZAÇÃO: Agrupa no Excel por Tipo de Documento e Ano
    if 'TIPO DE DOCUMENTO' in df_limpo.columns and 'ANO' in df_limpo.columns:
        df_limpo.sort_values(by=['TIPO DE DOCUMENTO', 'ANO'], ascending=[True, False], inplace=True)

    # 5. Maquiagem dos nomes principais
    nomes_bonitos = {
        'TITULO': 'Título da Obra',
        'AUTORES': 'Autores (e Orientadores)',
        'ANO': 'Ano',
        'TIPO DE DOCUMENTO': 'Tipo de Produção',
        'INSTITUICAO': 'Instituição',
        'PALAVRAS-CHAVE': 'Palavras-Chave'
    }
    df_limpo.rename(columns=nomes_bonitos, inplace=True)

    # 6. Limpa os "NaN" e deixa vazio
    df_limpo.fillna('', inplace=True)

    # 7. Gera e baixa o arquivo
    csv_texto = df_limpo.to_csv(index=False, sep=';', encoding='utf-8-sig')
    ui.download(csv_texto.encode('utf-8-sig'), 'Relatorio_Pesquisa_SofiaFeldman.csv')
    
# 1. SUBSTITUI O AZUL PADRÃO PELO VERDE-ESCURO INSTITUCIONAL
ui.colors(primary='#047857', secondary='#064e3b', accent='#10b981')

# Configuração global de fundo (tom claro esverdeado suave)
ui.query('body').style('background-color: #f0fdf4;')

# --- CABEÇALHO UTILITÁRIO ---
with ui.row().classes('w-full items-center justify-between bg-emerald-900 px-8 py-2 shadow-sm'):
    ui.label('HOSPITAL SOFIA FELDMAN - ENSINO E PESQUISA').classes('text-xs font-bold text-emerald-100 uppercase tracking-widest')
    
    # Links institucionais à direita
    with ui.row().classes('items-center gap-6'):
        ui.link('Portal Institucional', 'https://www.sofiafeldman.org.br').classes('text-xs text-emerald-100 hover:text-white no-underline transition-colors')

# --- ÁREA PRINCIPAL ---
with ui.column().classes('w-full items-center justify-center pt-10 pb-4 px-4 gap-4'):
    
    # Imagem grande em destaque
    ui.image('https://raw.githubusercontent.com/sabslobeu-arch/repositorio-sofia/main/logo-sofia.png').classes('w-72 max-w-md h-auto object-contain rounded-xl shadow-md')
    
    # Título de boas-vindas
    ui.label('Repositório Científico Sofia Feldman').classes('text-2xl font-bold text-emerald-950 text-center')

# --- CONTEÚDO PRINCIPAL COM ABAS ---
with ui.column().classes('w-full max-w-5xl mx-auto p-4 gap-6'):
    
    # DECLARAÇÃO DAS 6 ABAS
    with ui.tabs().classes('w-full bg-white rounded-xl shadow-sm p-1 text-emerald-800') as tabs:
        tab_busca = ui.tab('Busca', icon='search').classes('rounded-lg transition')
        tab_programas = ui.tab('Programas da Pós', icon='school').classes('rounded-lg transition')
        tab_equipe = ui.tab('Equipe de Ensino', icon='groups').classes('rounded-lg transition')
        tab_pesquisadores = ui.tab('Pesquisadores', icon='recent_actors').classes('rounded-lg transition')
        tab_contato = ui.tab('Contato', icon='mail').classes('rounded-lg transition')

    with ui.tab_panels(tabs, value=tab_busca).classes('w-full bg-transparent p-0'):
        
      
    
        # ========================================================
        # ABA 1: ACERVO E BUSCA
        # ========================================================
        with ui.tab_panel(tab_busca).classes('p-0 pt-8'):
            with ui.column().classes('w-full gap-6 max-w-5xl mx-auto'):
            
                # =========================================================
                # JANELAS (DIALOGS) DOS SLIDES DO CARROSSEL
                # =========================================================

                # JANELA 1: SOBRE O RCSF
                with ui.dialog() as dialog_sobre, ui.card().classes('max-w-lg p-6 rounded-2xl'):
                    with ui.row().classes('w-full items-center justify-between mb-2'):
                        ui.label('Sobre o Repositório Científico Sofia Feldman').classes('text-lg font-bold text-emerald-900')
                        ui.button(icon='close', on_click=dialog_sobre.close).props('flat round dense color="slate-6"')

                    ui.separator().classes('mb-4')

                    ui.label(
                        'O Repositório Científico Sofia Feldman (RCSF) é o ambiente digital oficial destinado '
                        'a reunir, preservar e dar visibilidade à produção científica e acadêmica '
                        'desenvolvida no âmbito do Hospital Sofia Feldman.'
                    ).classes('text-sm text-slate-700 leading-relaxed mb-3')

                    ui.label(
                        'De acesso aberto e gratuito, o acervo contempla trabalhos de conclusão de curso (TCCs), '
                        'dissertações, teses, artigos produzidos por residentes, '
                        'profissionais da instituição e pesquisadores parceiros, fortalecendo o ensino, a pesquisa '
                        'e a assistência humanizada no SUS.'
                    ).classes('text-sm text-slate-600 leading-relaxed mb-4')

                    with ui.row().classes('w-full justify-end'):
                        ui.button('Fechar', on_click=dialog_sobre.close).props('unelevated no-caps color="emerald-8"')

                # JANELA 2: SUBMISSÃO DE TRABALHOS
                with ui.dialog() as dialog_submissao, ui.card().classes('max-w-lg p-6 rounded-2xl'):
                    with ui.row().classes('w-full items-center justify-between mb-2'):
                        ui.label('Submissão de Trabalhos ao RCSF').classes('text-lg font-bold text-emerald-900')
                        ui.button(icon='close', on_click=dialog_submissao.close).props('flat round dense color="slate-6"')

                    ui.separator().classes('mb-4')

                    ui.label(
                        'A submissão de produções científicas (TCCs, dissertações, teses, e artigos) '
                        'para integração ao acervo do Repositório Científico Sofia Feldman (RCSF) deve ser solicitada '
                        'diretamente à Biblioteca do Hospital Sofia Feldman.'
                    ).classes('text-sm text-slate-700 leading-relaxed mb-3')

                    with ui.column().classes('gap-2 text-sm text-slate-700 bg-emerald-50/70 p-4 rounded-xl border border-emerald-100 mb-4'):
                        ui.label('Requisitos obrigatórios:').classes('font-bold text-emerald-900')
                        ui.label('• Encaminhar a versão final do trabalho (em formato PDF) para o e-mail da Biblioteca.')
                        ui.label('• Assinar o Termo de Responsabilidade e Autorização de Publicação, disponibilizado pela equipe da Biblioteca.')

                    with ui.row().classes('w-full items-center justify-between pt-1'):
                        ui.link(
                            'biblioteca@sofiafeldman.org.br',
                            'mailto:biblioteca@sofiafeldman.org.br'
                        ).classes('text-sm font-semibold text-emerald-800 hover:underline')
                        ui.button('Fechar', on_click=dialog_submissao.close).props('unelevated no-caps color="emerald-8"')

                # JANELA 3: ÚLTIMAS PUBLICAÇÕES (puxa automaticamente do df)
                # JANELA 3: ÚLTIMAS PUBLICAÇÕES
                with ui.dialog() as dialog_ultimas, ui.card().classes('max-w-lg w-full p-6 rounded-2xl'):
                    with ui.row().classes('w-full items-center justify-between mb-2'):
                        ui.label('Últimas Publicações no Acervo').classes('text-lg font-bold text-emerald-900')
                        ui.button(icon='close', on_click=dialog_ultimas.close).props('flat round dense color="slate-6"')

                    ui.separator().classes('mb-4')

                    ui.label(
                        'Confira as produções científicas mais recentes incorporadas ao Repositório Científico Sofia Feldman:'
                    ).classes('text-sm text-slate-600 mb-3')

                    container_ultimas = ui.column().classes('w-full gap-3 mb-4')

                    def ver_no_repositorio(titulo_escolhido: str):
                        dialog_ultimas.close()
                        busca_input.value = titulo_escolhido
                        executar_busca(False)

                    def abrir_ultimas_publicacoes():
                        container_ultimas.clear()
                        with container_ultimas:
                            try:
                                df_ultimas = pd.read_csv('https://docs.google.com/spreadsheets/d/e/2PACX-1vQQG779ehUZitbl1NCLdWpt-nR0QKC9qs80cH13ZYFzIPBevuGt8GDXnb4MafKsGvNKFVwle_AeslQK/pub?output=csv ').dropna(how='all')
                                df_ultimas.columns = [
                                    str(c).strip().lower()
                                    .replace('í', 'i').replace('á', 'a').replace('ã', 'a')
                                    .replace('é', 'e').replace('ó', 'o').replace('ç', 'c')
                                    for c in df_ultimas.columns
                                ]

                                col_titulo = next((c for c in df_ultimas.columns if 'titul' in c), None)
                                col_autor = next((c for c in df_ultimas.columns if 'autor' in c), None)
                                col_ano = next((c for c in df_ultimas.columns if 'ano' in c), None)

                                if not col_titulo:
                                    ui.label(f'Colunas encontradas: {list(df_ultimas.columns)}').classes('text-xs text-red-600')
                                else:
                                    df_validos = df_ultimas[df_ultimas[col_titulo].notna() & (df_ultimas[col_titulo].astype(str).str.strip() != '')]
                                    if not df_validos.empty:
                                        ultimos = df_validos.tail(3).iloc[::-1]
                                        for _, item in ultimos.iterrows():
                                            titulo = str(item.get(col_titulo, '')).strip()
                                            autores = str(item.get(col_autor, '')).strip() if col_autor else ''
                                            ano = str(item.get(col_ano, '')).strip() if col_ano else ''

                                            if autores.lower() == 'nan':
                                                autores = ''
                                            if ano.lower() == 'nan':
                                                ano = ''
                                            elif ano.endswith('.0'):
                                                ano = ano[:-2]

                                            with ui.card().classes('w-full p-3 bg-emerald-50/60 border border-emerald-100 rounded-xl shadow-none'):
                                                ui.label(titulo).classes('text-sm font-bold text-emerald-900 leading-snug')
                                                detalhe = ' • '.join(p for p in [autores, ano] if p)
                                                if detalhe:
                                                    ui.label(detalhe).classes('text-xs text-slate-600 mt-1')

                                                ui.button(
                                                    'Ver no Repositório',
                                                    icon='search',
                                                    on_click=lambda t=titulo: ver_no_repositorio(t)
                                                ).props('unelevated no-caps rounded size="sm" color="teal-8" text-color="white"').classes('mt-2 self-start font-semibold px-3 !bg-emerald-700 !text-white shadow-sm')
                                    else:
                                        ui.label('Nenhuma publicação encontrada no momento.').classes('text-sm text-slate-500 italic')
                            except Exception as e:
                                ui.label(f'Erro: {e}').classes('text-xs text-red-600')
                        dialog_ultimas.open()

                    with ui.row().classes('w-full justify-end'):
                        ui.button('Fechar', on_click=dialog_ultimas.close).props('unelevated no-caps color="emerald-8"')

                # JANELA 4: PESQUISA NO HSF E COMITÊ DE ÉTICA (CEP)
                with ui.dialog() as dialog_cep, ui.card().classes('max-w-lg p-6 rounded-2xl'):
                    with ui.row().classes('w-full items-center justify-between mb-2'):
                        ui.label('Pesquisa no HSF e Comitê de Ética (CEP)').classes('text-lg font-bold text-emerald-900')
                        ui.button(icon='close', on_click=dialog_cep.close).props('flat round dense color="slate-6"')

                    ui.separator().classes('mb-4')

                    ui.label(
                        'Todas as pesquisas envolvendo seres humanos a serem desenvolvidas no âmbito do '
                        'Hospital Sofia Feldman devem ser submetidas e aprovadas previamente pelo Comitê de Ética '
                        'em Pesquisa (CEP/HSF), conforme as resoluções vigentes do Conselho Nacional de Saúde.'
                    ).classes('text-sm text-slate-700 leading-relaxed mb-3')

                    ui.label(
                        'Acesse a página oficial do CEP no portal do Hospital Sofia Feldman para consultar '
                        'o calendário de reuniões, documentos necessários, fluxos de submissão e contatos.'
                    ).classes('text-sm text-slate-600 leading-relaxed mb-4')

                    with ui.row().classes('w-full items-center justify-between pt-1'):
                        ui.button(
                            'Acessar página do CEP',
                            icon='open_in_new',
                            on_click=lambda: ui.navigate.to('https://sofiafeldman.org.br/comite-etica-pesquisa/', new_tab=True)
                        ).props('unelevated no-caps rounded color="teal-8" text-color="white"').classes('font-semibold px-4 !bg-emerald-700 !text-white shadow-sm')
                        ui.button('Fechar', on_click=dialog_cep.close).props('flat no-caps color="slate-7"')
                # =========================================================
                # PAINEL HÍBRIDO DE MÉTRICAS (SEM SÉRIE HISTÓRICA POR ANO)
                # =========================================================
                SENHA_GESTAO = 'sofia2026'  # <-- Troque pela senha escolhida pela chefia

                with ui.dialog() as dialog_metricas, ui.card().classes('max-w-5xl w-full p-6 rounded-2xl bg-slate-50 max-h-[90vh] overflow-y-auto'):
                    with ui.row().classes('w-full items-center justify-between mb-2'):
                        with ui.row().classes('items-center gap-2'):
                            ui.icon('analytics', size='md').classes('text-teal-800')
                            ui.label('Métricas Científicas — RCSF').classes('text-xl font-bold text-slate-800')
                        ui.button(icon='close', on_click=dialog_metricas.close).props('flat round dense color="slate-6"')

                    ui.separator().classes('mb-4')
                    container_metricas = ui.column().classes('w-full gap-6')

                    def classificar_tipo_pesquisa(texto_bruto: str) -> str:
                        if not texto_bruto or str(texto_bruto).strip().lower() in ('', 'nan', 'none'):
                            return 'Não informado'

                        t = ' '.join(str(texto_bruto).lower().strip().split())
                        t = (
                            t.replace('á', 'a').replace('à', 'a').replace('ã', 'a').replace('â', 'a')
                             .replace('é', 'e').replace('ê', 'e').replace('í', 'i')
                             .replace('ó', 'o').replace('ô', 'o').replace('õ', 'o')
                             .replace('ú', 'u').replace('ç', 'c')
                        )

                        if 'revisao integrativa' in t:
                            return 'Revisão Integrativa'

                        if 'revisao' in t or 'bibliografica' in t:
                            return 'Outras Revisões e Escopo'

                        if 'relato de caso' in t or 'relato de experiencia' in t:
                            return 'Relato de Caso / Experiência'

                        if 'misto' in t or 'quanti-qualit' in t or 'quali/quantit' in t or ('qualitativa' in t and 'quantitativa' in t):
                            return 'Métodos Mistos / Quanti-Qualitativo'

                        if 'ensaio clinico' in t or 'quase experimental' in t or 'quase-experimental' in t:
                            return 'Ensaio Clínico / Quase-Experimental'

                        if 'qualitativ' in t:
                            return 'Estudo Qualitativo'

                        if any(k in t for k in [
                            'coorte', 'quantitativ', 'observacional', 'epidemiologico',
                            'transversal', 'retrospectiv', 'prospectiv', 'longitudinal',
                            'ecologico', 'documental'
                        ]):
                            return 'Estudo Quantitativo / Observacional'

                        if any(k in t for k in ['metodologic', 'protocolo', 'procedimento', 'analise']):
                            return 'Metodológico / Protocolo / Outros'

                        return 'Outros'

                    def gerar_pdf_gestao(
                        df_m: pd.DataFrame,
                        col_tipo_doc,
                        col_programa,
                        col_metodo,
                        col_palavras,
                        col_titulo,
                        col_orientador,
                        selecao: set[str] | None = None,
                        finalidade_texto: str = '',
                    ) -> bytes:
                        secoes = selecao or {'agregados'}
                        incluir_tudo_gestao = 'all' in secoes
                        incluir_agregados = 'agregados' in secoes

                        def tem(chave: str) -> bool:
                            if incluir_tudo_gestao:
                                return True
                            if incluir_agregados and chave != 'pesquisadores':
                                return True
                            return chave in secoes

                        mostrar_ranking_nominal = incluir_tudo_gestao or ('pesquisadores' in secoes and not incluir_agregados)

                        agora_br = datetime.now(ZoneInfo('America/Sao_Paulo'))
                        data_exportacao = agora_br.strftime('%d/%m/%Y às %H:%M (Horário de Brasília)')
                        total_obras = len(df_m)

                        buf_pdf = io.BytesIO()
                        doc = SimpleDocTemplate(
                            buf_pdf,
                            pagesize=A4,
                            leftMargin=1.5 * cm,
                            rightMargin=1.5 * cm,
                            topMargin=1.5 * cm,
                            bottomMargin=2.2 * cm,
                        )
                        styles = getSampleStyleSheet()
                        estilo_titulo = ParagraphStyle(
                            'TituloRelatorio',
                            parent=styles['Heading1'],
                            fontSize=14.5,
                            textColor=colors.HexColor('#0f172a'),
                            spaceAfter=3,
                        )
                        estilo_sub = ParagraphStyle(
                            'SubRelatorio',
                            parent=styles['Normal'],
                            fontSize=8.8,
                            textColor=colors.HexColor('#475569'),
                            spaceAfter=6,
                        )
                        estilo_aviso_topo = ParagraphStyle(
                            'AvisoTopo',
                            parent=styles['Normal'],
                            fontSize=8,
                            leading=10.5,
                            textColor=colors.HexColor('#1e293b'),
                            backColor=colors.HexColor('#f1f5f9'),
                            borderPadding=6,
                            spaceAfter=10,
                        )
                        estilo_sec = ParagraphStyle(
                            'SecRelatorio',
                            parent=styles['Heading2'],
                            fontSize=11,
                            textColor=colors.HexColor('#115e59'),
                            spaceBefore=10,
                            spaceAfter=5,
                        )
                        estilo_nota = ParagraphStyle(
                            'NotaRelatorio',
                            parent=styles['Normal'],
                            fontSize=8.5,
                            textColor=colors.HexColor('#334155'),
                            spaceAfter=8,
                        )

                        subtitulo_modo = (
                            'Uso Interno da Gestão (Inclui Indicadores Nominais)'
                            if mostrar_ranking_nominal
                            else 'Relatório Estatístico de Dados Agregados (Art. 22 e Anexo I – Política RCSF)'
                        )

                        elementos = [
                            Paragraph('Repositório Científico do Hospital Sofia Feldman (RCSF) — Acervo em Números', estilo_titulo),
                            Paragraph(f'<b>Extração oficial:</b> {data_exportacao} · <b>Modalidade:</b> {subtitulo_modo}', estilo_sub),
                        ]

                        finalidade_limpa = (finalidade_texto or '').strip()
                        if finalidade_limpa:
                            texto_box = (
                                f'<b>Solicitante / Finalidade Declarada (Item 3.1 do Anexo I):</b> {finalidade_limpa}<br/>'
                                '<i>Documento de acesso restrito fornecido pela Biblioteca exclusivamente para a finalidade acima declarada.</i>'
                            )
                        elif not mostrar_ranking_nominal:
                            texto_box = (
                                '<b>Conformidade Institucional (Art. 22 e Anexo I):</b> Relatório composto exclusivamente por '
                                '<b>dados agregados e estatísticos</b>, vedado o desvio de finalidade, comercialização ou compartilhamento não autorizado.'
                            )
                        else:
                            texto_box = (
                                '<b>Acesso Restrito — Gestão Interna:</b> Contém indicadores gerenciais internos do Hospital Sofia Feldman. '
                                'Vedada a circulação externa ou cessão para pesquisa com dados nominais (LGPD — Lei nº 13.709/2018).'
                            )
                        elementos.append(Paragraph(texto_box, estilo_aviso_topo))

                        if tem('resumo'):
                            total_tipos = 0
                            if col_tipo_doc:
                                s_t = df_m[col_tipo_doc].dropna().astype(str).str.strip()
                                total_tipos = s_t[(s_t != '') & (s_t.str.lower() != 'nan')].nunique()

                            total_programas = 0
                            if col_programa:
                                s_p = df_m[col_programa].dropna().astype(str).str.strip()
                                total_programas = s_p[(s_p != '') & (s_p.str.lower() != 'nan')].nunique()

                            col_revista = None
                            for col in df_m.columns:
                                if any(k in str(col).strip().lower() for k in ('revista', 'periodico', 'journal')):
                                    col_revista = col
                                    break

                            qtd_rev = 0
                            if col_revista and total_obras > 0:
                                s_rev = df_m[col_revista].dropna().astype(str).str.strip()
                                s_rev = s_rev[(s_rev != '') & (s_rev.str.lower() != 'nan') & (s_rev != '-')]
                                qtd_rev = len(s_rev)
                            perc_rev = round((qtd_rev / total_obras) * 100, 1) if total_obras else 0.0

                            tabela_resumo = Table([
                                ['Produções', 'Tipos Doc.', 'Programas', 'Fator de Impacto (Revistas)'],
                                [
                                    str(total_obras),
                                    str(total_tipos),
                                    str(total_programas),
                                    f'{perc_rev}% ({qtd_rev}/{total_obras})',
                                ],
                            ], colWidths=[3.8 * cm, 3.5 * cm, 3.8 * cm, 6.9 * cm])
                            tabela_resumo.setStyle(TableStyle([
                                ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f766e')),
                                ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                                ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                                ('FONTSIZE', (0, 0), (-1, -1), 8.5),
                                ('BACKGROUND', (0, 1), (-1, 1), colors.HexColor('#f8fafc')),
                                ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
                                ('PADDING', (0, 0), (-1, -1), 6),
                            ]))
                            elementos.append(tabela_resumo)
                            elementos.append(Spacer(1, 5))
                            elementos.append(Paragraph(
                                '<b>Fator de Impacto (Revistas):</b> Proporção do acervo publicado em revistas científicas cadastradas na planilha.',
                                estilo_nota,
                            ))

                        def fig_para_imagem(fig, largura_cm=18.0, altura_cm=6.0):
                            img_buf = io.BytesIO()
                            fig.savefig(img_buf, format='png', dpi=160, bbox_inches='tight')
                            plt.close(fig)
                            img_buf.seek(0)
                            return RLImage(img_buf, width=largura_cm * cm, height=altura_cm * cm)

                        if tem('tipo_doc') and col_tipo_doc:
                            cont_tipo = df_m[col_tipo_doc].dropna().astype(str).str.strip()
                            cont_tipo = cont_tipo[(cont_tipo != '') & (cont_tipo.str.lower() != 'nan')].value_counts()
                            if not cont_tipo.empty:
                                s_tipo_plot = cont_tipo.iloc[::-1]
                                fig, ax = plt.subplots(figsize=(8.8, 2.8))
                                ax.barh(s_tipo_plot.index.tolist(), s_tipo_plot.values.tolist(), color='#115e59')
                                ax.set_title('Produção por Tipo de Documento', fontsize=10, fontweight='bold', color='#0f172a')
                                ax.spines['top'].set_visible(False)
                                ax.spines['right'].set_visible(False)
                                elementos.append(Paragraph('Produção por Tipo de Documento', estilo_sec))
                                elementos.append(fig_para_imagem(fig, altura_cm=5.6))

                        if tem('metodo') and col_metodo:
                            cont_met = Counter()
                            for val in df_m[col_metodo].dropna():
                                cat = classificar_tipo_pesquisa(val)
                                if cat != 'Não informado':
                                    cont_met[cat] += 1
                            if cont_met:
                                top_met = list(reversed(cont_met.most_common(7)))
                                fig, ax = plt.subplots(figsize=(8.8, 3.1))
                                ax.barh([k for k, _ in top_met], [v for _, v in top_met], color='#0f766e')
                                ax.set_title('Mapa Metodológico (Tipo de Pesquisa)', fontsize=10, fontweight='bold', color='#0f172a')
                                ax.spines['top'].set_visible(False)
                                ax.spines['right'].set_visible(False)
                                elementos.append(Paragraph('Mapa Metodológico', estilo_sec))
                                elementos.append(fig_para_imagem(fig, altura_cm=6.2))

                        if tem('programas') and col_programa:
                            s_prog = df_m[col_programa].dropna().astype(str).str.strip()
                            s_prog = s_prog[(s_prog != '') & (s_prog.str.lower() != 'nan')].value_counts().head(5)
                            if not s_prog.empty:
                                s_plot = s_prog.iloc[::-1]
                                fig, ax = plt.subplots(figsize=(8.8, 2.7))
                                ax.barh(s_plot.index.tolist(), s_plot.values.tolist(), color='#0d9488')
                                ax.set_title('Top 5 Programas / Residências', fontsize=10, fontweight='bold', color='#0f172a')
                                ax.spines['top'].set_visible(False)
                                ax.spines['right'].set_visible(False)
                                elementos.append(Paragraph('Top 5 Programas / Residências', estilo_sec))
                                elementos.append(fig_para_imagem(fig, altura_cm=5.4))

                        if tem('nuvem') and col_palavras:
                            termos_cont = Counter()
                            for celula in df_m[col_palavras].dropna():
                                partes = re.split(r'[;,/•|\n]+|\.\s+', str(celula))
                                for p in partes:
                                    termo = p.strip().strip('.').strip()
                                    if len(termo) > 2 and termo.lower() != 'nan':
                                        termos_cont[termo.capitalize()] += 1
                            top_termos = termos_cont.most_common(10)
                            if top_termos:
                                termos_plot = list(reversed(top_termos))
                                fig, ax = plt.subplots(figsize=(8.8, 3.0))
                                ax.barh([k for k, _ in termos_plot], [v for _, v in termos_plot], color='#334155')
                                ax.set_title('Temas Mais Frequentes (Palavras-chave)', fontsize=10, fontweight='bold', color='#0f172a')
                                ax.spines['top'].set_visible(False)
                                ax.spines['right'].set_visible(False)
                                elementos.append(Paragraph('Temas Mais Frequentes (Palavras-chave)', estilo_sec))
                                elementos.append(fig_para_imagem(fig, altura_cm=6.0))

                        if tem('assistencial'):
                            mapa_setores = {
                                'Neonatologia / UTI Neonatal': ['neonat', 'utin', 'prematur', 'recem-nascido', 'recém-nascido', 'rn ', 'canguru', 'baixo peso'],
                                'Centro Obstétrico / Parto e Nascimento': ['parto', 'obstetr', 'cesar', 'trabalho de parto', 'intraparto', 'episiotom', 'lacerac', 'doula'],
                                'Aleitamento Materno / Banco de Leite': ['aleitamento', 'amamenta', 'leite humano', 'banco de leite', 'blh', 'lactac'],
                                'Gestação de Alto Risco / Casa da Gestante': ['gestac', 'pre-natal', 'pré-natal', 'puerper', 'gestante', 'hipertens', 'pre-eclamps', 'pré-eclâmps', 'cgp'],
                                'Gestão, Segurança e Qualidade Hospitalar': ['seguranca do paciente', 'segurança do paciente', 'gestao', 'gestão', 'indicador', 'protocolo', 'infecc', 'humanizac'],
                            }
                            cont_set = Counter()
                            for _, linha in df_m.iterrows():
                                txt_t = str(linha.get(col_titulo, '')).lower() if col_titulo else ''
                                txt_p = str(linha.get(col_palavras, '')).lower() if col_palavras else ''
                                texto_busca = f'{txt_t} {txt_p}'
                                for setor, radicais in mapa_setores.items():
                                    if any(r in texto_busca for r in radicais):
                                        cont_set[setor] += 1
                            if cont_set:
                                top_set = list(reversed(cont_set.most_common()))
                                fig, ax = plt.subplots(figsize=(8.8, 2.7))
                                ax.barh([k for k, _ in top_set], [v for _, v in top_set], color='#475569')
                                ax.set_title('Atuação Assistencial (Linhas de Cuidado)', fontsize=10, fontweight='bold', color='#0f172a')
                                ax.spines['top'].set_visible(False)
                                ax.spines['right'].set_visible(False)
                                elementos.append(Paragraph('Atuação Assistencial (Linhas de Cuidado)', estilo_sec))
                                elementos.append(fig_para_imagem(fig, altura_cm=5.4))

                        if mostrar_ranking_nominal and col_orientador and total_obras > 0:
                            padrao_titulos = re.compile(
                                r'\b('
                                r'profa?\.?|professora?|'
                                r'dra?\.?|doutora?|drª\.?|profª\.?|'
                                r'me\.?|ma\.?|mestra?|mestre|'
                                r'esp\.?|especialista|'
                                r'enfa?\.?|enfermeira?|enfermeiro|'
                                r'fisio\.?|fisioterapeuta|'
                                r'med\.?|médica?|médico|medica?|medico|'
                                r'nutri\.?|psic\.?|fono\.?|'
                                r'orientadora?|coorientadora?|co-orientadora?|pesquisadora?'
                                r')\b[\s\.:,-]*',
                                flags=re.IGNORECASE
                            )

                            def limpar_nome_pdf(texto_bruto: str):
                                limpo = re.sub(r'\([^)]*\)', ' ', texto_bruto)
                                for _ in range(3):
                                    limpo = padrao_titulos.sub(' ', limpo)
                                limpo = re.sub(r'^[\s\.,;:-]+|[\s\.,;:-]+$', '', limpo)
                                limpo = ' '.join(limpo.split())
                                if len(limpo) <= 2 or limpo.lower() == 'nan':
                                    return None, None
                                particulas = {'de', 'da', 'do', 'das', 'dos', 'e'}
                                nome_ex = ' '.join(
                                    p.lower() if p.lower() in particulas else p.capitalize()
                                    for p in limpo.split()
                                )
                                chave = (
                                    nome_ex.lower()
                                    .replace('á', 'a').replace('à', 'a').replace('ã', 'a').replace('â', 'a')
                                    .replace('é', 'e').replace('ê', 'e').replace('í', 'i')
                                    .replace('ó', 'o').replace('ô', 'o').replace('õ', 'o')
                                    .replace('ú', 'u').replace('ç', 'c')
                                )
                                return ' '.join(chave.split()), nome_ex

                            candidatos_pdf = []
                            for cel in df_m[col_orientador].dropna():
                                vistos_linha = set()
                                for parte in re.split(r'[;,/|\n]+|\s+e\s+', str(cel)):
                                    chave_raw, exibicao = limpar_nome_pdf(parte)
                                    if not exibicao or len(exibicao.split()) < 2:
                                        continue
                                    if chave_raw not in vistos_linha:
                                        vistos_linha.add(chave_raw)
                                        candidatos_pdf.append((chave_raw, exibicao))

                            chaves_ord = sorted({c for c, _ in candidatos_pdf}, key=len)
                            equiv_pdf = {}
                            for c in chaves_ord:
                                base_ant = None
                                for ant in chaves_ord:
                                    if ant == c:
                                        break
                                    if c.startswith(ant + ' '):
                                        base_ant = ant
                                        break
                                equiv_pdf[c] = base_ant or c

                            cont_pesq = Counter()
                            nomes_pesq = {}
                            for chave_raw, exibicao in candidatos_pdf:
                                c_final = equiv_pdf.get(chave_raw, chave_raw)
                                cont_pesq[c_final] += 1
                                if c_final not in nomes_pesq or len(exibicao) > len(nomes_pesq[c_final]):
                                    nomes_pesq[c_final] = exibicao

                            if cont_pesq:
                                linhas_tab = [['#', 'Pesquisador / Orientador', 'Produções', '% Acervo']]
                                for pos, (c_o, qtd_o) in enumerate(cont_pesq.most_common(10), start=1):
                                    perc_o = round((qtd_o / total_obras) * 100, 1)
                                    linhas_tab.append([str(pos), nomes_pesq[c_o], str(qtd_o), f'{perc_o}%'])

                                tab_pesq = Table(linhas_tab, colWidths=[1.2 * cm, 11.6 * cm, 2.6 * cm, 2.6 * cm])
                                tab_pesq.setStyle(TableStyle([
                                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f172a')),
                                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                                    ('FONTSIZE', (0, 0), (-1, -1), 8.5),
                                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
                                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
                                    ('PADDING', (0, 0), (-1, -1), 5),
                                ]))
                                elementos.append(Paragraph('Ranking de Pesquisadores / Orientadores (Uso Exclusivo Gestão)', estilo_sec))
                                elementos.append(tab_pesq)

                        def desenhar_rodape_legal(canvas, doc_atual):
                            canvas.saveState()
                            largura_pag, _ = A4
                            canvas.setStrokeColor(colors.HexColor('#cbd5e1'))
                            canvas.setLineWidth(0.5)
                            canvas.line(1.5 * cm, 1.75 * cm, largura_pag - 1.5 * cm, 1.75 * cm)

                            canvas.setFont('Helvetica', 6.8)
                            canvas.setFillColor(colors.HexColor('#475569'))
                            linha1 = (
                                'RCSF / Hospital Sofia Feldman — Documento de acesso restrito (Art. 22 e Anexo I da Política Institucional). '
                                'Uso vinculado exclusivamente à finalidade declarada.'
                            )
                            linha2 = (
                                f'Vedada comercialização, cessão a terceiros ou reidentificação de titulares (Lei nº 13.709/2018 - LGPD e Lei nº 9.610/1998). '
                                f'Extraído em {data_exportacao}.'
                            )
                            canvas.drawString(1.5 * cm, 1.35 * cm, linha1)
                            canvas.drawString(1.5 * cm, 0.98 * cm, linha2)
                            canvas.drawRightString(largura_pag - 1.5 * cm, 1.35 * cm, f'Pág. {doc_atual.page}')
                            canvas.restoreState()

                        doc.build(elementos, onFirstPage=desenhar_rodape_legal, onLaterPages=desenhar_rodape_legal)
                        buf_pdf.seek(0)
                        return buf_pdf.read()

                        # 2. Produção por Tipo de Documento (Área Pública)
                        if col_tipo_doc:
                            cont_tipo = df_m[col_tipo_doc].dropna().astype(str).str.strip()
                            cont_tipo = cont_tipo[(cont_tipo != '') & (cont_tipo.str.lower() != 'nan')].value_counts()
                            if not cont_tipo.empty:
                                s_tipo_plot = cont_tipo.iloc[::-1]
                                fig, ax = plt.subplots(figsize=(8.8, 2.8))
                                ax.barh(s_tipo_plot.index.tolist(), s_tipo_plot.values.tolist(), color='#115e59')
                                ax.set_title('Produção por Tipo de Documento', fontsize=10, fontweight='bold', color='#0f172a')
                                ax.spines['top'].set_visible(False)
                                ax.spines['right'].set_visible(False)
                                elementos.append(Paragraph('Produção por Tipo de Documento', estilo_sec))
                                elementos.append(fig_para_imagem(fig, altura_cm=5.6))

                        # 3. Mapa Metodológico (Área Pública)
                        if col_metodo:
                            cont_met = Counter()
                            for val in df_m[col_metodo].dropna():
                                cat = classificar_tipo_pesquisa(val)
                                if cat != 'Não informado':
                                    cont_met[cat] += 1
                            if cont_met:
                                top_met = list(reversed(cont_met.most_common(7)))
                                fig, ax = plt.subplots(figsize=(8.8, 3.1))
                                ax.barh([k for k, _ in top_met], [v for _, v in top_met], color='#0f766e')
                                ax.set_title('Mapa Metodológico (Tipo de Pesquisa)', fontsize=10, fontweight='bold', color='#0f172a')
                                ax.spines['top'].set_visible(False)
                                ax.spines['right'].set_visible(False)
                                elementos.append(Paragraph('Mapa Metodológico', estilo_sec))
                                elementos.append(fig_para_imagem(fig, altura_cm=6.2))

                        # 4. Top 5 Programas / Residências (Área Pública)
                        if col_programa:
                            s_prog = df_m[col_programa].dropna().astype(str).str.strip()
                            s_prog = s_prog[(s_prog != '') & (s_prog.str.lower() != 'nan')].value_counts().head(5)
                            if not s_prog.empty:
                                s_plot = s_prog.iloc[::-1]
                                fig, ax = plt.subplots(figsize=(8.8, 2.7))
                                ax.barh(s_plot.index.tolist(), s_plot.values.tolist(), color='#0d9488')
                                ax.set_title('Top 5 Programas / Residências', fontsize=10, fontweight='bold', color='#0f172a')
                                ax.spines['top'].set_visible(False)
                                ax.spines['right'].set_visible(False)
                                elementos.append(Paragraph('Top 5 Programas / Residências', estilo_sec))
                                elementos.append(fig_para_imagem(fig, altura_cm=5.4))

                        # 5. Temas Mais Frequentes / Palavras-chave (Área Pública)
                        if col_palavras:
                            termos_cont = Counter()
                            for celula in df_m[col_palavras].dropna():
                                partes = re.split(r'[;,/•|\n]+|\.\s+', str(celula))
                                for p in partes:
                                    termo = p.strip().strip('.').strip()
                                    if len(termo) > 2 and termo.lower() != 'nan':
                                        termos_cont[termo.capitalize()] += 1
                            top_termos = termos_cont.most_common(10)
                            if top_termos:
                                termos_plot = list(reversed(top_termos))
                                fig, ax = plt.subplots(figsize=(8.8, 3.0))
                                ax.barh([k for k, _ in termos_plot], [v for _, v in termos_plot], color='#334155')
                                ax.set_title('Temas Mais Frequentes (Palavras-chave)', fontsize=10, fontweight='bold', color='#0f172a')
                                ax.spines['top'].set_visible(False)
                                ax.spines['right'].set_visible(False)
                                elementos.append(Paragraph('Temas Mais Frequentes (Palavras-chave)', estilo_sec))
                                elementos.append(fig_para_imagem(fig, altura_cm=6.0))

                        # 6. Atuação Assistencial (Área Restrita)
                        mapa_setores = {
                            'Neonatologia / UTI Neonatal': ['neonat', 'utin', 'prematur', 'recem-nascido', 'recém-nascido', 'rn ', 'canguru', 'baixo peso'],
                            'Centro Obstétrico / Parto e Nascimento': ['parto', 'obstetr', 'cesar', 'trabalho de parto', 'intraparto', 'episiotom', 'lacerac', 'doula'],
                            'Aleitamento Materno / Banco de Leite': ['aleitamento', 'amamenta', 'leite humano', 'banco de leite', 'blh', 'lactac'],
                            'Gestação de Alto Risco / Casa da Gestante': ['gestac', 'pre-natal', 'pré-natal', 'puerper', 'gestante', 'hipertens', 'pre-eclamps', 'pré-eclâmps', 'cgp'],
                            'Gestão, Segurança e Qualidade Hospitalar': ['seguranca do paciente', 'segurança do paciente', 'gestao', 'gestão', 'indicador', 'protocolo', 'infecc', 'humanizac'],
                        }
                        cont_set = Counter()
                        for _, linha in df_m.iterrows():
                            txt_t = str(linha.get(col_titulo, '')).lower() if col_titulo else ''
                            txt_p = str(linha.get(col_palavras, '')).lower() if col_palavras else ''
                            texto_busca = f'{txt_t} {txt_p}'
                            for setor, radicais in mapa_setores.items():
                                if any(r in texto_busca for r in radicais):
                                    cont_set[setor] += 1
                        if cont_set:
                            top_set = list(reversed(cont_set.most_common()))
                            fig, ax = plt.subplots(figsize=(8.8, 2.7))
                            ax.barh([k for k, _ in top_set], [v for _, v in top_set], color='#475569')
                            ax.set_title('Atuação Assistencial (Linhas de Cuidado)', fontsize=10, fontweight='bold', color='#0f172a')
                            ax.spines['top'].set_visible(False)
                            ax.spines['right'].set_visible(False)
                            elementos.append(Paragraph('Atuação Assistencial (Área Restrita)', estilo_sec))
                            elementos.append(fig_para_imagem(fig, altura_cm=5.4))

                        # 7. Ranking de Pesquisadores / Orientadores (Área Restrita)
                        if col_orientador and total_obras > 0:
                            padrao_titulos = re.compile(
                                r'\b('
                                r'profa?\.?|professora?|'
                                r'dra?\.?|doutora?|drª\.?|profª\.?|'
                                r'me\.?|ma\.?|mestra?|mestre|'
                                r'esp\.?|especialista|'
                                r'enfa?\.?|enfermeira?|enfermeiro|'
                                r'fisio\.?|fisioterapeuta|'
                                r'med\.?|médica?|médico|medica?|medico|'
                                r'nutri\.?|psic\.?|fono\.?|'
                                r'orientadora?|coorientadora?|co-orientadora?|pesquisadora?'
                                r')\b[\s\.:,-]*',
                                flags=re.IGNORECASE
                            )

                            def limpar_nome_pdf(texto_bruto: str):
                                limpo = re.sub(r'\([^)]*\)', ' ', texto_bruto)
                                for _ in range(3):
                                    limpo = padrao_titulos.sub(' ', limpo)
                                limpo = re.sub(r'^[\s\.,;:-]+|[\s\.,;:-]+$', '', limpo)
                                limpo = ' '.join(limpo.split())
                                if len(limpo) <= 2 or limpo.lower() == 'nan':
                                    return None, None
                                particulas = {'de', 'da', 'do', 'das', 'dos', 'e'}
                                nome_ex = ' '.join(
                                    p.lower() if p.lower() in particulas else p.capitalize()
                                    for p in limpo.split()
                                )
                                chave = (
                                    nome_ex.lower()
                                    .replace('á', 'a').replace('à', 'a').replace('ã', 'a').replace('â', 'a')
                                    .replace('é', 'e').replace('ê', 'e').replace('í', 'i')
                                    .replace('ó', 'o').replace('ô', 'o').replace('õ', 'o')
                                    .replace('ú', 'u').replace('ç', 'c')
                                )
                                return ' '.join(chave.split()), nome_ex

                            candidatos_pdf = []
                            for cel in df_m[col_orientador].dropna():
                                vistos_linha = set()
                                for parte in re.split(r'[;,/|\n]+|\s+e\s+', str(cel)):
                                    chave_raw, exibicao = limpar_nome_pdf(parte)
                                    if not exibicao or len(exibicao.split()) < 2:
                                        continue
                                    if chave_raw not in vistos_linha:
                                        vistos_linha.add(chave_raw)
                                        candidatos_pdf.append((chave_raw, exibicao))

                            chaves_ord = sorted({c for c, _ in candidatos_pdf}, key=len)
                            equiv_pdf = {}
                            for c in chaves_ord:
                                base_ant = None
                                for ant in chaves_ord:
                                    if ant == c:
                                        break
                                    if c.startswith(ant + ' '):
                                        base_ant = ant
                                        break
                                equiv_pdf[c] = base_ant or c

                            cont_pesq = Counter()
                            nomes_pesq = {}
                            for chave_raw, exibicao in candidatos_pdf:
                                c_final = equiv_pdf.get(chave_raw, chave_raw)
                                cont_pesq[c_final] += 1
                                if c_final not in nomes_pesq or len(exibicao) > len(nomes_pesq[c_final]):
                                    nomes_pesq[c_final] = exibicao

                            if cont_pesq:
                                linhas_tab = [['#', 'Pesquisador / Orientador', 'Produções', '% Acervo']]
                                for pos, (c_o, qtd_o) in enumerate(cont_pesq.most_common(10), start=1):
                                    perc_o = round((qtd_o / total_obras) * 100, 1)
                                    linhas_tab.append([str(pos), nomes_pesq[c_o], str(qtd_o), f'{perc_o}%'])

                                tab_pesq = Table(linhas_tab, colWidths=[1.2 * cm, 11.6 * cm, 2.6 * cm, 2.6 * cm])
                                tab_pesq.setStyle(TableStyle([
                                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#0f172a')),
                                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                                    ('FONTSIZE', (0, 0), (-1, -1), 8.5),
                                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
                                    ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
                                    ('PADDING', (0, 0), (-1, -1), 5),
                                ]))
                                elementos.append(Paragraph('Ranking de Pesquisadores / Orientadores (Área Restrita)', estilo_sec))
                                elementos.append(tab_pesq)

                        doc.build(elementos)
                        buf_pdf.seek(0)
                        return buf_pdf.read()
                    
                    def abrir_painel_metricas():
                        container_metricas.clear()
                        with container_metricas:
                            try:
                                df_m = pd.read_csv('https://docs.google.com/spreadsheets/d/e/2PACX-1vQQG779ehUZitbl1NCLdWpt-nR0QKC9qs80cH13ZYFzIPBevuGt8GDXnb4MafKsGvNKFVwle_AeslQK/pub?output=csv ').dropna(how='all')

                                # Função auxiliar para localizar colunas ignorando acentos/maiúsculas
                                def achar_col(*termos):
                                    for c in df_m.columns:
                                        c_limpo = (
                                            str(c).strip().lower()
                                            .replace('í', 'i').replace('á', 'a').replace('ã', 'a')
                                            .replace('é', 'e').replace('ê', 'e').replace('ó', 'o')
                                            .replace('õ', 'o').replace('ú', 'u').replace('ç', 'c')
                                        )
                                        if any(t in c_limpo for t in termos):
                                            return c
                                    return None

                                col_tipo_doc = achar_col('tipo de doc', 'documento')
                                col_titulo = achar_col('titul')
                                col_autores = achar_col('autor')
                                col_orientador = achar_col('orientador', 'pesquisador')
                                col_metodo = achar_col('tipo de pesq', 'metod')
                                col_programa = achar_col('programa', 'pos')
                                col_palavras = achar_col('palavra', 'chave')

                                if col_titulo:
                                    df_m = df_m[df_m[col_titulo].notna() & (df_m[col_titulo].astype(str).str.strip() != '')]

                                total_obras = len(df_m)

                                if total_obras == 0:
                                    ui.label('Nenhum dado disponível para gerar indicadores.').classes('text-slate-500 italic')
                                else:
                                    # ---------------------------------------------------------
                                    # 1. PLACAR PRINCIPAL (TOTAL + TIPOLOGIAS + PROGRAMAS)
                                    # ---------------------------------------------------------
                                    qtd_tipos = 0
                                    if col_tipo_doc:
                                        s_t = df_m[col_tipo_doc].dropna().astype(str).str.strip()
                                        qtd_tipos = s_t[(s_t != '') & (s_t.str.lower() != 'nan')].nunique()

                                    qtd_programas = 0
                                    if col_programa:
                                        s_p = df_m[col_programa].dropna().astype(str).str.strip()
                                        qtd_programas = s_p[(s_p != '') & (s_p.str.lower() != 'nan')].nunique()

                                    with ui.row().classes('w-full gap-4 flex-wrap'):
                                        with ui.card().classes('flex-1 min-w-[200px] p-4 bg-white border border-slate-200 border-l-4 border-l-teal-800 rounded-xl shadow-none'):
                                            ui.label('TOTAL DE PRODUÇÕES').classes('text-xs font-semibold tracking-wider text-slate-500')
                                            ui.label(str(total_obras)).classes('text-3xl font-bold text-teal-900 mt-1')
                                            ui.label('Patrimônio científico cadastrado').classes('text-xs text-slate-500')

                                        with ui.card().classes('flex-1 min-w-[200px] p-4 bg-white border border-slate-200 border-l-4 border-l-teal-600 rounded-xl shadow-none'):
                                            ui.label('TIPOLOGIAS DOCUMENTAIS').classes('text-xs font-semibold tracking-wider text-slate-500')
                                            ui.label(str(qtd_tipos)).classes('text-3xl font-bold text-slate-800 mt-1')
                                            ui.label('Formatos acadêmicos distintos').classes('text-xs text-slate-500')

                                        with ui.card().classes('flex-1 min-w-[200px] p-4 bg-white border border-slate-200 border-l-4 border-l-slate-600 rounded-xl shadow-none'):
                                            ui.label('PROGRAMAS VINCULADOS').classes('text-xs font-semibold tracking-wider text-slate-500')
                                            ui.label(str(qtd_programas)).classes('text-3xl font-bold text-slate-800 mt-1')
                                            ui.label('Frentes de pós e residência no acervo').classes('text-xs text-slate-500')

                                
                                    # ---------------------------------------------------------
                                    # 2. PRODUÇÃO POR TIPO DE DOCUMENTO (ROSCA)
                                    # ---------------------------------------------------------
                                    with ui.row().classes('w-full gap-4 flex-wrap'):
                                        with ui.card().classes('w-full p-4 bg-white border border-slate-200 rounded-xl shadow-none'):
                                            ui.label('Produção por Tipo de Documento').classes('text-sm font-bold text-slate-800 mb-2')
                                            if col_tipo_doc:
                                                cont_tipo = df_m[col_tipo_doc].dropna().astype(str).str.strip()
                                                cont_tipo = cont_tipo[(cont_tipo != '') & (cont_tipo.str.lower() != 'nan')].value_counts()
                                                dados_pizza = [{'name': k, 'value': int(v)} for k, v in cont_tipo.items()]
                                                ui.echart({
                                                    'tooltip': {'trigger': 'item'},
                                                    'color': ['#115e59', '#0f766e', '#334155', '#64748b', '#0d9488', '#94a3b8'],
                                                    'legend': {'bottom': 0, 'textStyle': {'fontSize': 11}},
                                                    'series': [{
                                                        'type': 'pie',
                                                        'radius': ['42%', '70%'],
                                                        'center': ['50%', '44%'],
                                                        'itemStyle': {'borderRadius': 6, 'borderColor': '#fff', 'borderWidth': 2},
                                                        'label': {'show': True, 'formatter': '{c}'},
                                                        'data': dados_pizza,
                                                    }]
                                                }).classes('w-full h-64')
                                            else:
                                                ui.label('Coluna Tipo de documento não encontrada.').classes('text-xs text-slate-500')

                                   
                        
                                # ---------------------------------------------------------
                                # 3. MAPA METODOLÓGICO (BARRAS HORIZONTAIS - SEM CORTES)
                                # ---------------------------------------------------------
                                
                                    # ---------------------------------------------------------
                                    # 4. TOP 5 PROGRAMAS / RESIDÊNCIAS (ESPAÇO PRÓPRIO)
                                    # ---------------------------------------------------------
                                    with ui.card().classes('w-full p-4 bg-white border border-slate-200 rounded-xl shadow-none'):
                                        ui.label('Top 5 Programas de Residências').classes('text-sm font-bold text-slate-800')
                                        ui.label('Programas com maior volume de produções no acervo').classes('text-xs text-slate-500 mb-3')
                                        if col_programa:
                                            s_prog = df_m[col_programa].dropna().astype(str).str.strip()
                                            s_prog = s_prog[(s_prog != '') & (s_prog.str.lower() != 'nan')].value_counts().head(5)
                                            max_p = s_prog.max() if not s_prog.empty else 1
                                            for prog, qtd_p in s_prog.items():
                                                with ui.column().classes('w-full gap-1 mb-2.5'):
                                                    with ui.row().classes('w-full justify-between text-xs'):
                                                        ui.label(prog).classes('font-medium text-slate-700')
                                                        ui.label(f'{qtd_p} produções').classes('font-bold text-teal-900')
                                                    ui.linear_progress(value=qtd_p / max_p, show_value=False).props('color="teal-8" track-color="grey-3" rounded').classes('h-2')
                                        else:
                                            ui.label('Coluna Programa da pós não encontrada.').classes('text-xs text-slate-500')

                                    # ---------------------------------------------------------
                                    # 5. NUVEM DE CONHECIMENTO (ESPAÇO PRÓPRIO - FORMATO DE NUVEM)
                                    # ---------------------------------------------------------
                                    with ui.card().classes('w-full p-4 bg-white border border-slate-200 rounded-xl shadow-none'):
                                        ui.label('Nuvem de Conhecimento').classes('text-sm font-bold text-slate-800')
                                        ui.label('Tamanho proporcional à frequência das palavras-chave no acervo').classes('text-xs text-slate-500 mb-2')

                                        termos_cont = Counter()
                                        if col_palavras:
                                            for celula in df_m[col_palavras].dropna():
                                                partes = re.split(r'[;,/•|\n]+|\.\s+', str(celula))
                                                for p in partes:
                                                    termo = p.strip().strip('.').strip()
                                                    if len(termo) > 2 and termo.lower() != 'nan':
                                                        termos_cont[termo.capitalize()] += 1

                                        top_termos = termos_cont.most_common(16)
                                        if top_termos:
                                            max_freq = max(q for _, q in top_termos) or 1
                                            min_freq = min(q for _, q in top_termos)

                                            import math
                                            paleta = ['#0f766e', '#115e59', '#1e293b', '#334155', '#0d9488', '#475569']
                                            pontos_nuvem = []
                                            total_p = len(top_termos)

                                            for idx, (termo, freq) in enumerate(top_termos):
                                                if max_freq == min_freq:
                                                    tam_fonte = 18
                                                else:
                                                    tam_fonte = int(12 + ((freq - min_freq) / (max_freq - min_freq)) * 16)

                                                angulo = idx * 2.39996
                                                raio = 0.18 + 0.72 * math.sqrt((idx + 0.5) / total_p)
                                                x_pos = round(5 + raio * 3.8 * math.cos(angulo), 2)
                                                y_pos = round(5 + raio * 2.6 * math.sin(angulo), 2)

                                                pontos_nuvem.append({
                                                    'name': termo,
                                                    'value': [x_pos, y_pos, freq],
                                                    'label': {
                                                        'show': True,
                                                        'formatter': termo,
                                                        'fontSize': tam_fonte,
                                                        'fontWeight': 'bold' if freq >= max_freq * 0.6 else 'normal',
                                                        'color': paleta[idx % len(paleta)],
                                                    }
                                                })

                                            ui.echart({
                                                'tooltip': {
                                                    'trigger': 'item',
                                                    'formatter': '{b}: {c[2]} ocorrência(s)'
                                                },
                                                'grid': {'left': 0, 'right': 0, 'top': 0, 'bottom': 0},
                                                'xAxis': {'min': 0, 'max': 10, 'show': False},
                                                'yAxis': {'min': 0, 'max': 10, 'show': False},
                                                'series': [{
                                                    'type': 'scatter',
                                                    'symbolSize': 1,
                                                    'data': pontos_nuvem,
                                                }]
                                            }).classes('w-full h-72')
                                        else:
                                            ui.label('Nenhuma palavra-chave cadastrada.').classes('text-xs text-slate-500')
                                            
                                    # ---------------------------------------------------------
                                    # ÁREA RESTRITA DA GESTÃO (PROTEGIDA POR SENHA)
                                    # ---------------------------------------------------------
                                    try:
                                        ui.separator().classes('my-2')
                                        with ui.card().classes('w-full p-4 bg-slate-100 border border-slate-300 rounded-xl shadow-none'):
                                            with ui.row().classes('w-full items-center justify-between flex-wrap gap-3'):
                                                with ui.row().classes('items-center gap-2'):
                                                    ui.icon('lock', size='sm').classes('text-slate-700')
                                                    with ui.column().classes('gap-0'):
                                                        ui.label('Painel Estratégico da Gestão').classes('text-sm font-bold text-slate-800')
                                                        ui.label('Acesso restrito à coordenação: ranking por programas e pesquisadores').classes('text-xs text-slate-600')

                                                linha_login = ui.row().classes('items-center gap-2')
                                                with linha_login:
                                                    senha_input = ui.input(placeholder='Senha da gestão', password=True, password_toggle_button=True).props('dense outlined bg-color="white"').classes('w-44')
            
                                                area_restrita = ui.column().classes('w-full gap-4 mt-4')
                                                area_restrita.visible = False

                                                def desbloquear_gestao():
                                                    if senha_input.value == SENHA_GESTAO:
                                                        area_restrita.visible = True
                                                        linha_login.visible = False
                                                        ui.notify('Painel da Gestão desbloqueado.', color='positive')
                                                    else:
                                                        ui.notify('Senha incorreta.', color='negative')
                
                                                with linha_login:
                                                    ui.button('Desbloquear', icon='key', on_click=desbloquear_gestao).props('unelevated no-caps color="teal-9" text-color="white"').classes('!bg-teal-800 !text-white font-semibold px-3')
                
                                                with area_restrita:
                                                    opcoes_pdf = {
                                                        'agregados': 'Todos Agregados (Para Pesquisa — Sem Ranking)',
                                                        'all': 'Relatório Completo (Gestão Interna — Com Ranking)',
                                                        'resumo': 'Resumo e Revistas',
                                                        'tipo_doc': 'Tipo de documento',
                                                        'metodo': 'Mapa metodológico',
                                                        'programas': 'Top 5 programas',
                                                        'nuvem': 'Nuvem de palavras',
                                                        'assistencial': 'Atuação assistencial',
                                                        'pesquisadores': 'Ranking de Pesquisadores (Restrito Gestão)',
                                                    }
                
                                                    with ui.card().classes('w-full bg-slate-50 border border-slate-200 p-3 mb-2 shadow-none'):
                                                        ui.label('Exportação Oficial em PDF (Art. 22 e Anexo I — Política RCSF)').classes(
                                                            'text-xs font-bold text-teal-900 uppercase tracking-wide'
                                                        )
                                                        with ui.row().classes('w-full items-center gap-3 flex-wrap mt-2'):
                                                            selecao_pdf = ui.select(
                                                                options=opcoes_pdf,
                                                                multiple=True,
                                                                value=['agregados'],
                                                                label='Recorte do Relatório (Princípio da Necessidade)',
                                                            ).props('outlined dense').classes('min-w-[260px] flex-1 bg-white')
                
                                                            campo_finalidade = ui.input(
                                                                label='Solicitante / Finalidade declarada (opcional)',
                                                                placeholder='Ex.: Maria Silva (TCR) — Levantamento bibliométrico',
                                                            ).props('outlined dense clearable').classes('min-w-[260px] flex-1 bg-white')
                
                                                            def exportar_relatorio_pdf():
                                                                valores = set(selecao_pdf.value or [])
                                                                if not valores:
                                                                    ui.notify('Selecione ao menos uma seção para exportar.', type='warning')
                                                                    return
                                                                pdf_bytes = gerar_pdf_gestao(
                                                                    df_m,
                                                                    col_tipo_doc,
                                                                    col_programa,
                                                                    col_metodo,
                                                                    col_palavras,
                                                                    col_titulo,
                                                                    col_orientador,
                                                                    selecao=valores,
                                                                    finalidade_texto=campo_finalidade.value or '',
                                                                )
                                                                sufixo = 'gestao' if ('all' in valores or 'pesquisadores' in valores) else 'dados_agregados'
                                                                ui.download(pdf_bytes, filename=f'relatorio_rcsf_{sufixo}.pdf')
                                                                ui.notify('PDF gerado com sucesso.', type='positive')
                
                                                            ui.button(
                                                                'Exportar PDF',
                                                                icon='picture_as_pdf',
                                                                on_click=exportar_relatorio_pdf,
                                                            ).props('unelevated color="teal-9"')
                
                                                    # 3. MAPA METODOLÓGICO (BARRAS HORIZONTAIS - SEM CORTES)
                                                    with ui.card().classes('w-full p-4 bg-white border border-slate-200 rounded-xl shadow-none'):
                                                        ui.label('Mapa Metodológico').classes('text-sm font-bold text-slate-800')
                                                        ui.label('Distribuição das metodologias de pesquisa').classes('text-xs text-slate-500 mb-2')
                
                                                        if col_metodo:
                                                            cont_met = Counter()
                                                            for val in df_m[col_metodo].dropna():
                                                                cat = classificar_tipo_pesquisa(val)
                                                                if cat != 'Não informado':
                                                                    cont_met[cat] += 1
                
                                                            if cont_met:
                                                                total_met = sum(cont_met.values()) or 1
                                                                top_met = cont_met.most_common(7)
                                                                top_met_plot = list(reversed(top_met))
                
                                                                categorias_y = [nome for nome, _ in top_met_plot]
                                                                valores_x = [
                                                                    {
                                                                        'value': int(qtd),
                                                                        'perc': round((qtd / total_met) * 100, 1)
                                                                    }
                                                                    for _, qtd in top_met_plot
                                                                ]
                
                                                                ui.echart({
                                                                    'tooltip': {
                                                                        'trigger': 'axis',
                                                                        'axisPointer': {'type': 'shadow'},
                                                                        'formatter': '{b}: {c} ({data.perc}%)'
                                                                    },
                                                                    'grid': {
                                                                        'left': '4%',
                                                                        'right': '10%',
                                                                        'top': '4%',
                                                                        'bottom': '4%',
                                                                        'containLabel': True
                                                                    },
                                                                    'xAxis': {
                                                                        'type': 'value',
                                                                        'splitLine': {'lineStyle': {'color': '#e2e8f0'}}
                                                                    },
                                                                    'yAxis': {
                                                                        'type': 'category',
                                                                        'data': categorias_y,
                                                                        'axisLabel': {
                                                                            'color': '#334155',
                                                                            'fontSize': 11
                                                                        }
                                                                    },
                                                                    'series': [{
                                                                        'type': 'bar',
                                                                        'barWidth': '58%',
                                                                        'itemStyle': {
                                                                            'color': '#0f766e',
                                                                            'borderRadius': [0, 6, 6, 0]
                                                                        },
                                                                        'label': {
                                                                            'show': True,
                                                                            'position': 'right',
                                                                            'formatter': '{c}',
                                                                            'color': '#0f172a',
                                                                            'fontSize': 11,
                                                                            'fontWeight': 'bold'
                                                                        },
                                                                        'data': valores_x
                                                                    }]
                                                                }).classes('w-full h-60')
                                                            else:
                                                                ui.label('Nenhuma metodologia informada.').classes('text-xs text-slate-500')
                                                        else:
                                                            ui.label('Coluna Tipo de pesquisa não encontrada.').classes('text-xs text-slate-500')
                
                                                    with ui.row().classes('w-full gap-4 flex-wrap'):
                                                        # Atuação Assistencial (Área Restrita - Gestão)
                                                        with ui.card().classes('flex-1 min-w-[280px] p-4 bg-white border border-slate-200 rounded-xl shadow-none'):
                                                            ui.label('Atuação Assistencial (Linhas de Cuidado)').classes('text-sm font-bold text-slate-800')
                                                            ui.label('Setores identificados nos temas e títulos dos estudos').classes('text-xs text-slate-500 mb-3')
                
                                                            mapa_setores = {
                                                                'Neonatologia / UTI Neonatal': ['neonat', 'utin', 'prematur', 'recem-nascido', 'recém-nascido', 'rn ', 'canguru', 'baixo peso'],
                                                                'Centro Obstétrico / Parto e Nascimento': ['parto', 'obstetr', 'cesar', 'trabalho de parto', 'intraparto', 'episiotom', 'lacerac', 'doula'],
                                                                'Aleitamento Materno / Banco de Leite': ['aleitamento', 'amamenta', 'leite humano', 'banco de leite', 'blh', 'lactac'],
                                                                'Gestação de Alto Risco / Casa da Gestante': ['gestac', 'pre-natal', 'pré-natal', 'puerper', 'gestante', 'hipertens', 'pre-eclamps', 'pré-eclâmps', 'cgp'],
                                                                'Gestão, Segurança e Qualidade Hospitalar': ['seguranca do paciente', 'segurança do paciente', 'gestao', 'gestão', 'indicador', 'protocolo', 'infecc', 'humanizac'],
                                                            }
                                                            contagem_setores = Counter()
                                                            for _, linha in df_m.iterrows():
                                                                txt_t = str(linha.get(col_titulo, '')).lower() if col_titulo else ''
                                                                txt_p = str(linha.get(col_palavras, '')).lower() if col_palavras else ''
                                                                texto_busca = f'{txt_t} {txt_p}'
                                                                for setor, radicais in mapa_setores.items():
                                                                    if any(r in texto_busca for r in radicais):
                                                                        contagem_setores[setor] += 1
                
                                                            if contagem_setores:
                                                                max_setor = max(contagem_setores.values()) or 1
                                                                for setor, qtd_s in contagem_setores.most_common():
                                                                    with ui.column().classes('w-full gap-1 mb-2'):
                                                                        with ui.row().classes('w-full justify-between text-xs'):
                                                                            ui.label(setor).classes('font-medium text-slate-700')
                                                                            ui.label(f'{qtd_s} estudos').classes('font-semibold text-teal-900')
                                                                        ui.linear_progress(value=qtd_s / max_setor, show_value=False).props('color="blue-grey-7" track-color="grey-3" rounded').classes('h-2')
                                                            else:
                                                                ui.label('Nenhum setor identificado automaticamente.').classes('text-xs text-slate-500')
                
                                                        # Fator de Impacto (Placar Simples com Explicação para Diretoria)
                                                        with ui.card().classes('flex-1 min-w-[260px] p-4 bg-white border border-slate-200 border-l-4 border-l-teal-800 rounded-xl shadow-none'):
                                                            ui.label('FATOR DE IMPACTO (REVISTAS)').classes('text-xs font-semibold tracking-wider text-slate-500')
                
                                                            col_revista = achar_col('revista', 'periodico', 'journal')
                                                            if col_revista and total_obras > 0:
                                                                s_rev = df_m[col_revista].dropna().astype(str).str.strip()
                                                                s_rev = s_rev[(s_rev != '') & (s_rev.str.lower() != 'nan') & (s_rev != '-')]
                
                                                                qtd_rev = len(s_rev)
                                                                perc_rev = round((qtd_rev / total_obras) * 100, 1)
                
                                                                ui.label(f'{perc_rev}%').classes('text-3xl font-bold text-teal-900 mt-1')
                                                                ui.label(f'{qtd_rev} de {total_obras} produções em revistas').classes('text-xs font-semibold text-slate-700 mt-1')
                                                                ui.label(
                                                                    'Proporção do acervo publicado em revistas científicas cadastradas na planilha.'
                                                                ).classes('text-xs text-slate-500 mt-1 leading-snug')
                                                            else:
                                                                ui.label('0%').classes('text-3xl font-bold text-teal-900 mt-1')
                                                                ui.label('Sem registros de revista na planilha').classes('text-xs font-semibold text-slate-700 mt-1')
                                                                ui.label(
                                                                    'Proporção do acervo publicado em revistas científicas cadastradas na planilha.'
                                                                ).classes('text-xs text-slate-500 mt-1 leading-snug')
                
                                                        # 7. Ranking de Orientadores / Pesquisadores (Área Restrita - Gestão)
                                                        with ui.card().classes('flex-1 min-w-[280px] p-4 bg-white border border-slate-200 rounded-xl shadow-none'):
                                                            padrao_titulos = re.compile(
                                                                r'\b('
                                                                r'profa?\.?|professora?|'
                                                                r'dra?\.?|doutora?|drª\.?|profª\.?|'
                                                                r'me\.?|ma\.?|mestra?|mestre|'
                                                                r'esp\.?|especialista|'
                                                                r'enfa?\.?|enfermeira?|enfermeiro|'
                                                                r'fisio\.?|fisioterapeuta|'
                                                                r'med\.?|médica?|médico|medica?|medico|'
                                                                r'nutri\.?|psic\.?|fono\.?|'
                                                                r'orientadora?|coorientadora?|co-orientadora?|pesquisadora?'
                                                                r')\b[\s\.:,-]*',
                                                                flags=re.IGNORECASE
                                                            )
                
                                                            def limpar_e_chavear_nome(texto_bruto: str):
                                                                limpo = re.sub(r'\([^)]*\)', ' ', texto_bruto)
                                                                for _ in range(3):
                                                                    limpo = padrao_titulos.sub(' ', limpo)
                                                                limpo = re.sub(r'^[\s\.,;:-]+|[\s\.,;:-]+$', '', limpo)
                                                                limpo = ' '.join(limpo.split())
                
                                                                if len(limpo) <= 2 or limpo.lower() == 'nan':
                                                                    return None, None
                
                                                                particulas = {'de', 'da', 'do', 'das', 'dos', 'e'}
                                                                nome_exibicao = ' '.join(
                                                                    p.lower() if p.lower() in particulas else p.capitalize()
                                                                    for p in limpo.split()
                                                                )
                
                                                                chave = (
                                                                    nome_exibicao.lower()
                                                                    .replace('á', 'a').replace('à', 'a').replace('ã', 'a').replace('â', 'a')
                                                                    .replace('é', 'e').replace('ê', 'e').replace('í', 'i')
                                                                    .replace('ó', 'o').replace('ô', 'o').replace('õ', 'o')
                                                                    .replace('ú', 'u').replace('ç', 'c')
                                                                )
                                                                return chave, nome_exibicao
                
                                                            ui.label('Ranking de Pesquisadores / Orientadores').classes('text-sm font-bold text-slate-800 mb-2')
                
                                                            def normalizar_chave_pessoa(nome_exibicao: str) -> str:
                                                                sem_acento = (
                                                                    nome_exibicao.lower()
                                                                    .replace('á', 'a').replace('à', 'a').replace('ã', 'a').replace('â', 'a')
                                                                    .replace('é', 'e').replace('ê', 'e').replace('í', 'i')
                                                                    .replace('ó', 'o').replace('ô', 'o').replace('õ', 'o')
                                                                    .replace('ú', 'u').replace('ç', 'c')
                                                                )
                                                                return ' '.join(sem_acento.split())
                
                                                            candidatos_por_linha = []
                                                            if col_orientador:
                                                                for cel in df_m[col_orientador].dropna():
                                                                    vistos_na_linha = set()
                                                                    for parte in re.split(r'[;,/|\n]+|\s+e\s+', str(cel)):
                                                                        _, exibicao = limpar_e_chavear_nome(parte)
                                                                        if not exibicao:
                                                                            continue
                                                                        tokens = exibicao.split()
                                                                        if len(tokens) < 2:
                                                                            continue
                                                                        chave_raw = normalizar_chave_pessoa(exibicao)
                                                                        if chave_raw not in vistos_na_linha:
                                                                            vistos_na_linha.add(chave_raw)
                                                                            candidatos_por_linha.append((chave_raw, exibicao))
                
                                                            chaves_unicas = sorted({c for c, _ in candidatos_por_linha}, key=len)
                                                            mapa_equivalencia = {}
                                                            for c in chaves_unicas:
                                                                base_existente = None
                                                                for anterior in chaves_unicas:
                                                                    if anterior == c:
                                                                        break
                                                                    if c.startswith(anterior + ' '):
                                                                        base_existente = anterior
                                                                        break
                                                                mapa_equivalencia[c] = base_existente or c
                
                                                            cont_orient = Counter()
                                                            nomes_orient_display = {}
                                                            for chave_raw, exibicao in candidatos_por_linha:
                                                                chave_final = mapa_equivalencia.get(chave_raw, chave_raw)
                                                                cont_orient[chave_final] += 1
                                                                if chave_final not in nomes_orient_display or len(exibicao) > len(nomes_orient_display[chave_final]):
                                                                    nomes_orient_display[chave_final] = exibicao
                
                                                            if cont_orient:
                                                                for pos, (chave_o, qtd_o) in enumerate(cont_orient.most_common(10), start=1):
                                                                    perc_o = round((qtd_o / total_obras) * 100, 1)
                                                                    nome_final = nomes_orient_display[chave_o]
                                                                    with ui.row().classes('w-full justify-between items-center py-1 border-b border-slate-100 text-xs'):
                                                                        ui.label(f'{pos}. {nome_final}').classes('text-slate-700 font-medium')
                                                                        ui.label(f'{qtd_o} ({perc_o}%)').classes('px-2 py-0.5 bg-slate-100 text-teal-900 rounded font-semibold')
                                                            else:
                                                                ui.label('Sem dados de pesquisadores/orientadores.').classes('text-xs text-slate-500')
                                            except Exception as e:
                                                ui.label(f'Erro ao carregar métricas: {e}').classes('text-xs text-red-600')
                
                                            dialog_metricas.open()
                
                                        with ui.row().classes('w-full justify-end mt-2'):
                                            ui.button('Fechar', on_click=dialog_metricas.close).props('unelevated no-caps color="teal-9" text-color="white"').classes('!bg-teal-800 !text-white font-semibold px-5')
    
                # =========================================================
                # CARROSSEL DE DESTAQUES (4 SLIDES - PALETA CONFORTÁVEL)
                # =========================================================
                with ui.carousel(animated=True, arrows=True, navigation=True).props(
                    'autoplay=6000 infinite transition-prev="slide-right" transition-next="slide-left" control-color="white"'
                ).classes('w-full h-56 sm:h-60 rounded-2xl shadow-sm overflow-hidden mb-6 bg-teal-900'):

                    # SLIDE 1: Sobre o Repositório
                    with ui.carousel_slide().classes('p-0 bg-gradient-to-r from-teal-900 via-teal-800 to-slate-800 flex items-center justify-center'):
                        with ui.row().classes('w-full max-w-4xl px-12 sm:px-16 items-center justify-between flex-wrap gap-4'):
                            with ui.column().classes('gap-1 max-w-xl'):
                                ui.label('ACESSO ABERTO • HOSPITAL SOFIA FELDMAN').classes('text-xs font-semibold tracking-widest text-teal-200/90')
                                ui.label('Bem-vindo ao RCSF').classes('text-2xl sm:text-3xl font-bold text-slate-50 leading-tight')
                                ui.label(
                                    'Conheça a plataforma dedicada à preservação e divulgação da produção científica e acadêmica do HSF.'
                                ).classes('text-sm text-slate-200 mt-1')
                            ui.button(
                                'Sobre o Repositório',
                                icon='info',
                                on_click=dialog_sobre.open
                            ).props('unelevated no-caps rounded color="grey-2" text-color="teal-10"').classes('font-semibold px-5 py-2 shadow-sm !bg-slate-100 !text-teal-950 hover:!bg-white')

                

                    # SLIDE 2: Como Submeter seu Trabalho
                    with ui.carousel_slide().classes('p-0 bg-gradient-to-r from-slate-800 via-teal-900 to-emerald-900 flex items-center justify-center'):
                        with ui.row().classes('w-full max-w-4xl px-12 sm:px-16 items-center justify-between flex-wrap gap-4'):
                            with ui.column().classes('gap-1 max-w-xl'):
                                ui.label('SUBMISSÃO DE PRODUÇÕES').classes('text-xs font-semibold tracking-widest text-teal-200/90')
                                ui.label('Como Submeter seu Trabalho').classes('text-2xl sm:text-3xl font-bold text-slate-50 leading-tight')
                                ui.label(
                                    'Envie seu TCC, artigo ou dissertação para compor o acervo científico do Hospital Sofia Feldman.'
                                ).classes('text-sm text-slate-200 mt-1')
                            ui.button(
                                'Ver Orientações',
                                icon='upload_file',
                                on_click=dialog_submissao.open
                            ).props('unelevated no-caps rounded color="grey-2" text-color="teal-10"').classes('font-semibold px-5 py-2 shadow-sm !bg-slate-100 !text-teal-950 hover:!bg-white')

                    # SLIDE 3: Últimas Publicações
                    with ui.carousel_slide().classes('p-0 bg-gradient-to-r from-emerald-900 via-teal-900 to-slate-800 flex items-center justify-center'):
                        with ui.row().classes('w-full max-w-4xl px-12 sm:px-16 items-center justify-between flex-wrap gap-4'):
                            with ui.column().classes('gap-1 max-w-xl'):
                                ui.label('NOVIDADES NO ACERVO').classes('text-xs font-semibold tracking-widest text-teal-200/90')
                                ui.label('Últimas Publicações').classes('text-2xl sm:text-3xl font-bold text-slate-50 leading-tight')
                                ui.label(
                                    'Acompanhe os trabalhos científicos, TCCs e artigos recém-publicados no repositório.'
                                ).classes('text-sm text-slate-200 mt-1')
                            ui.button(
                                'Ver Recentes',
                                icon='auto_stories',
                                on_click=abrir_ultimas_publicacoes
                            ).props('unelevated no-caps rounded color="grey-2" text-color="teal-10"').classes('font-semibold px-5 py-2 shadow-sm !bg-slate-100 !text-teal-950 hover:!bg-white')

                    # SLIDE 4: Pesquisa no HSF / Comitê de Ética (CEP)
                    with ui.carousel_slide().classes('p-0 bg-gradient-to-r from-teal-950 via-teal-900 to-slate-800 flex items-center justify-center'):
                        with ui.row().classes('w-full max-w-4xl px-12 sm:px-16 items-center justify-between flex-wrap gap-4'):
                            with ui.column().classes('gap-1 max-w-xl'):
                                ui.label('ÉTICA E PESQUISA').classes('text-xs font-semibold tracking-widest text-teal-200/90')
                                ui.label('Pesquisa no HSF e CEP').classes('text-2xl sm:text-3xl font-bold text-slate-50 leading-tight')
                                ui.label(
                                    'Consulte as diretrizes do Comitê de Ética em Pesquisa para desenvolver estudos no hospital.'
                                ).classes('text-sm text-slate-200 mt-1')
                            ui.button(
                                'Saiba Mais',
                                icon='verified_user',
                                on_click=dialog_cep.open
                            ).props('unelevated no-caps rounded color="grey-2" text-color="teal-10"').classes('font-semibold px-5 py-2 shadow-sm !bg-slate-100 !text-teal-950 hover:!bg-white')

                    # SLIDE 5: Indicadores e Métricas do Acervo
                    with ui.carousel_slide().classes('p-0 bg-gradient-to-r from-slate-900 via-teal-900 to-teal-800 flex items-center justify-center'):
                        with ui.row().classes('w-full max-w-4xl px-12 sm:px-16 items-center justify-between flex-wrap gap-4'):
                            with ui.column().classes('gap-1 max-w-xl'):
                                ui.label('TRANSPARÊNCIA E IMPACTO').classes('text-xs font-semibold tracking-widest text-teal-200/90')
                                ui.label('Indicadores Científicos').classes('text-2xl sm:text-3xl font-bold text-slate-50 leading-tight')
                                ui.label(
                                    'Explore as estatísticas do acervo e metodologias.'
                                ).classes('text-sm text-slate-200 mt-1')
                            ui.button(
                                'Ver Métricas',
                                icon='analytics',
                                on_click=abrir_painel_metricas
                            ).props('unelevated no-caps rounded color="grey-2" text-color="teal-10"').classes('font-semibold px-5 py-2 shadow-sm !bg-slate-100 !text-teal-950 hover:!bg-white')
                
                # 1. BARRA DE PESQUISA PRINCIPAL
                with ui.card().classes('w-full p-2 bg-white rounded-full shadow-md border border-emerald-100'):
                    with ui.row().classes('w-full items-center no-wrap pl-4'):
                        ui.icon('search', size='1.5rem', color='emerald-600')
                        busca_input = ui.input(placeholder='Pesquisar título, autor, palavras-chave...').classes('flex-grow px-2 text-lg').props('borderless')

                        ui.button('Filtros', icon='tune', on_click=lambda: modal_filtros.open()).classes('text-emerald-800 bg-emerald-50 hover:bg-emerald-100 rounded-full px-4 py-2 shadow-none font-bold mr-2')
                        ui.button('Buscar', on_click=lambda: executar_busca(False)).classes('bg-emerald-700 hover:bg-emerald-800 text-white rounded-full px-8 py-2 shadow-sm font-bold')

                # --- JANELA DA LGPD ---
               # 1. MODAL ATUALIZADO (Termos de Uso, Privacidade e LGPD)
                with ui.dialog() as modal_lgpd:
                    with ui.card().classes('w-full max-w-3xl p-6 sm:p-8 bg-white rounded-xl no-wrap').style('max-width: 800px; width: 95vw;'):
                        with ui.row().classes('w-full items-center justify-between mb-4 no-wrap'):
                            ui.label('Termos de Uso, Privacidade e LGPD').classes('text-xl sm:text-2xl font-bold text-slate-800')
                            ui.icon('gavel', size='2rem', color='emerald-700')

                        with ui.scroll_area().classes('w-full h-[55vh] pr-4'):
                            with ui.column().classes('w-full gap-3 text-slate-600 text-sm text-justify'):
                                ui.label(
                                    'O Repositório Científico Sofia Feldman (RCSF) possui finalidade exclusivamente acadêmica, '
                                    'científica e histórica, visando à preservação e à disseminação em Acesso Aberto da produção '
                                    'intelectual vinculada ao Hospital Sofia Feldman.'
                                )

                                ui.label('Licença de Uso (Acesso Aberto):').classes('font-bold text-slate-800 mt-2')
                                ui.label(
                                    'Salvo indicação expressa em contrário, as obras disponibilizadas no RCSF são regidas pela licença '
                                    'Creative Commons Atribuição – Não Comercial – Sem Derivações 4.0 Internacional (CC BY-NC-ND 4.0). '
                                    'É permitida a leitura, o download e a citação com crédito obrigatório aos autores, sendo vedados o '
                                    'uso comercial e a modificação ou criação de obras derivadas.'
                                )

                                ui.label('Responsabilidade Intelectual, Autoral e Uso de IA:').classes('font-bold text-slate-800 mt-2')
                                ui.label(
                                    'O conteúdo, a veracidade dos dados, a originalidade e todo e qualquer uso de ferramentas de '
                                    'Inteligência Artificial (IA) na elaboração das obras depositadas são de responsabilidade integral '
                                    'e exclusiva de seus respectivos depositantes. O Hospital Sofia Feldman atua apenas como depositário '
                                    'e divulgador, não se responsabilizando por infrações de direitos autorais, plágio, uso antiético de IA '
                                    'ou violação de dados de terceiros. As pesquisas envolvendo seres humanos devem possuir aprovação '
                                    'prévia de Comitê de Ética em Pesquisa (CEP), quando aplicável.'
                                )

                                ui.label('Base Legal e Metadados (LGPD):').classes('font-bold text-slate-800 mt-2')
                                ui.label(
                                    'O tratamento de dados pessoais estritamente acadêmicos (como nomes de autores, orientadores e '
                                    'vínculo institucional, inclusive para fins de busca e exportação bibliográfica) é realizado com base '
                                    'no Art. 4º, inciso II, alínea "b", e no Art. 7º, inciso IV, da Lei Geral de Proteção de Dados '
                                    '(Lei nº 13.709/2018), que resguardam o tratamento para fins exclusivos acadêmicos e de pesquisa.'
                                )

                                ui.label('Direitos do Titular e Solicitação de Retirada:').classes('font-bold text-slate-800 mt-2')
                                ui.label(
                                    'Autores podem solicitar correção de metadados ou revogação voluntária do depósito (efetivada em até '
                                    '30 dias). Terceiros interessados podem solicitar a retirada de obra mediante comprovação documental da '
                                    'irregularidade alegada, assegurada a suspensão imediata e preventiva em casos de risco a pacientes ou '
                                    'exposição de dados pessoais sensíveis. As solicitações devem ser encaminhadas à Biblioteca ou à Linha '
                                    'de Ensino e Pesquisa (LEP) do Hospital Sofia Feldman.'
                                )

                        with ui.row().classes('w-full justify-end mt-4 pt-4 border-t border-slate-100'):
                            ui.button('Entendi e Fechar', on_click=modal_lgpd.close).classes(
                                'bg-emerald-700 hover:bg-emerald-800 text-white font-bold rounded-lg px-6 shadow-sm'
                            )

                # 2. BANNER DISCRETO NO RODAPÉ (aparece apenas no primeiro acesso)
                banner_aviso = ui.card().classes(
                    'fixed bottom-4 left-1/2 -translate-x-1/2 z-50 w-[95%] max-w-4xl '
                    'bg-slate-900/95 text-slate-100 p-4 rounded-xl shadow-2xl border border-slate-700 hidden'
                )

                def aceitar_aviso():
                    ui.run_javascript("localStorage.setItem('rcsf_aviso_ciente', 'true')")
                    banner_aviso.classes(add='hidden')

                async def verificar_banner():
                    ciente = await ui.run_javascript("localStorage.getItem('rcsf_aviso_ciente')")
                    if ciente != 'true':
                        banner_aviso.classes(remove='hidden')

                with banner_aviso:
                    with ui.row().classes('w-full items-center justify-between gap-4 no-wrap'):
                        with ui.row().classes('items-center gap-3'):
                            ui.icon('info', size='1.5rem', color='emerald-400')
                            ui.label(
                                'O RCSF disponibiliza produções em Acesso Aberto (CC BY-NC-ND 4.0). '
                                'Ao navegar, você declara ciência dos nossos Termos de Uso e Aviso de Privacidade.'
                            ).classes('text-xs sm:text-sm text-slate-200')

                        with ui.row().classes('items-center gap-2 shrink-0'):
                            ui.button('Ler Termos', on_click=modal_lgpd.open).props('flat dense').classes(
                                'text-emerald-400 hover:text-emerald-300 text-xs sm:text-sm font-semibold'
                            )
                            ui.button('Ciente', on_click=aceitar_aviso).classes(
                                'bg-emerald-700 hover:bg-emerald-600 text-white text-xs sm:text-sm font-bold rounded-lg px-4'
                            )

                ui.timer(0.1, verificar_banner, once=True)
                
                # 2. POP-UP DE BUSCA AVANÇADA
                modal_filtros = ui.dialog()
                with modal_filtros, ui.card().classes('w-full max-w-3xl p-6 bg-white rounded-2xl shadow-xl'):
                    with ui.row().classes('w-full justify-between items-center mb-2'):
                        with ui.row().classes('items-center gap-2'):
                            ui.icon('tune', size='1.5rem', color='emerald-800')
                            ui.label('Filtros Avançados').classes('text-xl font-bold text-emerald-900')
                        ui.button(icon='close', on_click=modal_filtros.close).props('flat round').classes('text-slate-400 hover:text-slate-600')
                
                    ui.label('Preencha apenas os campos que desejar para refinar a sua busca.').classes('text-sm text-slate-500 mb-6')
                
                    with ui.column().classes('w-full gap-4'):
                        with ui.row().classes('w-full gap-4 no-wrap'):
                            filtro_titulo = ui.input(label='Título').classes('w-1/2').props('outlined dense')
                            filtro_pesquisador = ui.input(label='Pesquisador/Autor').classes('w-1/2').props('outlined dense')
                        
                        with ui.row().classes('w-full gap-4 no-wrap'):
                            palavras_chave = ui.input(label='Palavras-chave').classes('w-1/2').props('outlined dense')
                            
                            # --- NOVO: Substituímos o input de Metodologia pelo select de Tipo ---
                            opcoes_tipo = ['Todos', 'Artigo', 'TCR', 'Tese', 'Dissertação']
                            filtro_tipo = ui.select(label='Tipo de Documento', options=opcoes_tipo, value='Todos').classes('w-1/4').props('outlined dense')
                            
                            filtro_ano = ui.input(label='Ano').classes('w-1/4').props('outlined dense')
                        
                        with ui.row().classes('w-full gap-4 mt-2 items-center'):
                            programa_principal = ui.select(
                                label='Programa da Pós / Residência', 
                                options=['Todos', 'Residência Médica em Ginecologia e Obstetrícia', 'Residência Médica em Neonatologia', 'Residência em Enfermagem e Obstetrícia', 'Residência Multiprofissional em Neonatologia'], 
                                value='Todos'
                            ).classes('flex-grow').props('outlined dense')
                        
                            enfase_multi = ui.select(
                                label='Selecione a Ênfase', 
                                options=['Todas as Ênfases', 'Psicologia', 'Terapia Ocupacional', 'Fisioterapia', 'Serviço Social', 'Fonoaudiologia', 'Nutrição', 'Enfermagem', 'Farmácia'], 
                                value='Todas as Ênfases'
                            ).classes('w-1/3').props('outlined dense')
                            enfase_multi.visible = False
                        
                            def atualizar_enfase(e):
                                if e.value == 'Residência Multiprofissional em Neonatologia':
                                    enfase_multi.visible = True
                                else:
                                    enfase_multi.visible = False
                                    enfase_multi.set_value('Todas as Ênfases')
                                
                            programa_principal.on_value_change(atualizar_enfase)
                        
                    with ui.row().classes('w-full justify-end gap-3 mt-6 pt-4 border-t border-slate-100'):
                        def limpar_filtros():
                            filtro_titulo.set_value('')
                            palavras_chave.set_value('')
                            
                            # --- ATUALIZADO: O botão "Limpar Tudo" agora reseta o filtro de Tipo ---
                            filtro_tipo.set_value('Todos')
                            
                            filtro_pesquisador.set_value('')
                            programa_principal.set_value('Todos')
                            enfase_multi.set_value('Todas as Ênfases')
                            filtro_ano.set_value('')

                        ui.button('Limpar Tudo', on_click=limpar_filtros).classes('text-slate-600 bg-white hover:bg-slate-100 border border-slate-200 rounded-lg px-4 shadow-none')
                        ui.button('Aplicar Filtros', icon='check', on_click=lambda: [executar_busca(True), modal_filtros.close()]).classes('bg-emerald-700 hover:bg-emerald-800 text-white font-bold rounded-lg px-6 shadow-sm')

                # --- ESPAÇO DAS ETIQUETAS VERDES (FILTROS ATIVOS) ---
                area_filtros_ativos = ui.row().classes('w-full items-center gap-2 mt-2 px-4')
            
                # --- ÁREA DE RESULTADOS ---
                area_resultados = ui.column().classes('w-full mt-4')
                area_resultados.visible = False 
            
                with area_resultados:
                    ui.label('Resultados Encontrados').classes('text-xl font-bold text-emerald-900 mb-2 px-2')
                    container_resultados = ui.column().classes('w-full gap-4')


                # 4. FUNÇÃO DE BUSCA 
                def executar_busca(is_avancada):
                    area_resultados.visible = False
                    container_resultados.clear() 
                    area_filtros_ativos.clear() # Limpa etiquetas antigas
                
                    termo_principal = busca_input.value.lower().strip() if busca_input.value else ""
                
                    if not is_avancada and not termo_principal:
                        ui.notify('Digite algo para pesquisar.', color='warning')
                        return
                    
                    ui.notify('Consultando o acervo...', color='info')

                    # DESENHANDO AS ETIQUETAS VERDES
                    filtros_aplicados = []
                    if is_avancada:
                        if filtro_titulo.value: filtros_aplicados.append(f"Título: {filtro_titulo.value}")
                        if palavras_chave.value: filtros_aplicados.append(f"Palavras-chave: {palavras_chave.value}")
                        
                        # --- ATUALIZADO: Agora mostra a etiqueta do Tipo de Documento ---
                        if filtro_tipo.value and filtro_tipo.value != 'Todos': 
                            filtros_aplicados.append(f"Tipo: {filtro_tipo.value}")
                            
                        if filtro_pesquisador.value: filtros_aplicados.append(f"Autor: {filtro_pesquisador.value}")
                        if filtro_ano.value: filtros_aplicados.append(f"Ano: {filtro_ano.value}")
                        
                        if programa_principal.value and programa_principal.value != 'Todos':
                            filtros_aplicados.append(f"Programa: {programa_principal.value}")
                        if enfase_multi.value and enfase_multi.value != 'Todas as Ênfases' and enfase_multi.visible:
                            filtros_aplicados.append(f"Ênfase: {enfase_multi.value}")
                        
                    if filtros_aplicados:
                        with area_filtros_ativos:
                            ui.label('Filtros ativos:').classes('text-sm font-bold text-slate-500 mr-2')
                            for tag in filtros_aplicados:
                                ui.label(tag).classes('bg-emerald-100 text-emerald-800 text-xs font-bold px-3 py-1 rounded-full border border-emerald-200 shadow-sm')

                    try:
                        # >>> NÃO ESQUEÇA DE COLAR O SEU LINK AQUI DE NOVO <<<
                        link_google_csv = 'https://docs.google.com/spreadsheets/d/e/2PACX-1vQQG779ehUZitbl1NCLdWpt-nR0QKC9qs80cH13ZYFzIPBevuGt8GDXnb4MafKsGvNKFVwle_AeslQK/pub?output=csv '
                    
                        df = pd.read_csv(link_google_csv)
                        df = df.fillna('') 
                    
                        colunas = df.columns.tolist()
                        if len(colunas) > 0 and '<!doctype html>' in str(colunas[0]).lower():
                            ui.notify('⚠️ ALERTA: O link lido não é um CSV válido.', color='negative')
                            return
                    
                        planilha_real = []
                        for linha in df.to_dict('records'):
                            # Limpa os nomes das colunas (tira espaços e põe maiúscula)
                            linha_limpa = {str(chave).strip().upper(): valor for chave, valor in linha.items()}
                            
                            # --- LIMPANDO O ANO DECIMAL (Tira o .0) ---
                            ano = str(linha_limpa.get('ANO', ''))
                            if ano.endswith('.0'):
                                linha_limpa['ANO'] = ano.replace('.0', '')
                            
                            # --- O NOSSO ESCUDO ANTI-FANTASMA ---
                            titulo = str(linha_limpa.get('TITULO', '')).strip().lower()
                            
                            # Só adiciona na planilha real se o título não estiver vazio e não for 'nan'
                            if titulo != '' and titulo != 'nan':
                                planilha_real.append(linha_limpa)
                    
                        resultados_encontrados = []
                        
  
                        for doc in planilha_real:
                            d_titulo = str(doc.get('TITULO', '')).lower()
                            d_autores = str(doc.get('AUTORES', '')).lower()
                            d_chaves = str(doc.get('PALAVRAS-CHAVES', '')).lower()
                            d_doi = str(doc.get('DOI', '')).lower()
                            d_ano = str(doc.get('ANO', '')).lower()
                            d_programa = str(doc.get('PROGRAMA DA POS', '')).lower()
                            d_metodologia = str(doc.get('TIPO DE PESQUISA', '')).lower()
                            d_revista = str(doc.get('REVISTA', '')).lower()
                        
                            # --- AS NOVAS COLUNAS SENDO LIDAS AQUI ---
                            d_revista = str(doc.get('REVISTA', '')).lower()
                            d_pesq_vinc = str(doc.get('ORIENTADOR/PESQUISADOR', '')).lower()
                            d_instituicao = str(doc.get('INSTITUIÇÃO', '')).lower()
                        
                            
                            # A "sopa de letrinhas" atualizada
                            texto_completo = f"{d_titulo} {d_autores} {d_chaves} {d_doi} {d_metodologia} {d_revista} {d_pesq_vinc} {d_instituicao}"
                            
                            # 1. A VARIÁVEL NASCE AQUI COMO VERDADEIRA (Tem que ter essa linha!)
                            passou_no_filtro = True
                            
                            # --- O DETETIVE DA BUSCA CORRIGIDO ---
                            if termo_principal != "" and termo_principal not in texto_completo:
                                # 2. O FALSE TEM QUE TER O 'F' MAIÚSCULO
                                passou_no_filtro = False
                            
                            if is_avancada and passou_no_filtro:
                                if filtro_titulo.value and str(filtro_titulo.value).lower().strip() not in d_titulo: passou_no_filtro = False
                                if palavras_chave.value and str(palavras_chave.value).lower().strip() not in d_chaves: passou_no_filtro = False
                                
                                # --- O NOVO FILTRO DE TIPO AQUI ---
                                if filtro_tipo.value and filtro_tipo.value != 'Todos':
                                    tipo_planilha = str(doc.get('TIPO DE DOCUMENTO', '')).lower()
                                    if str(filtro_tipo.value).lower().strip() not in tipo_planilha:
                                        passou_no_filtro = False
                                        
                                # --- ATUALIZADO: Agora procura tanto nos Autores quanto no Orientador/Pesquisador ---
                                if filtro_pesquisador.value:
                                    termo_pesq = str(filtro_pesquisador.value).lower().strip()
                                    if termo_pesq not in d_autores and termo_pesq not in d_pesq_vinc:
                                        passou_no_filtro = False
                                        
                                if filtro_ano.value and str(filtro_ano.value).lower().strip() not in d_ano: passou_no_filtro = False
                                
                                prog_selecionado = programa_principal.value
                                enf_selecionada = enfase_multi.value
                            
                                if prog_selecionado != 'Todos':
                                    texto_busca_programa = prog_selecionado.lower()
                                    if prog_selecionado == 'Residência Multiprofissional em Neonatologia' and enf_selecionada != 'Todas as Ênfases':
                                        texto_busca_programa = f"residência multiprofissional em neonatologia (ênfase em {enf_selecionada.lower()})"
                                
                                    if texto_busca_programa not in d_programa: passou_no_filtro = False
                                
                            if passou_no_filtro:
                                resultados_encontrados.append(doc)
                    
                        area_resultados.visible = True
                    
                        with container_resultados:
                            if len(resultados_encontrados) > 0:
                                
                                # --- FUNÇÃO DE EXPORTAÇÃO ---
                                def exportar_resultados():
                                    import pandas as pd
                                    import numpy as np

                                    df_export = pd.DataFrame(resultados_encontrados)

                                    # Bloqueio duplo: por nome da coluna e por conteúdo (links ou .pdf)
                                    termos_proibidos = [
                                        'arquivo', 'pdf', 'link', 'url', 'drive', 'caminho', 'path',
                                        'caae', 'termo', 'embargo', 'observa'
                                    ]
                                    colunas_para_apagar = []
                                    for col in df_export.columns:
                                        nome_min = str(col).lower()
                                        if any(termo in nome_min for termo in termos_proibidos):
                                            colunas_para_apagar.append(col)
                                            continue
                                        valores_str = df_export[col].astype(str).str.lower()
                                        if valores_str.str.contains(r'https?://|\.pdf\b', regex=True, na=False).any():
                                            colunas_para_apagar.append(col)

                                    df_export.drop(columns=colunas_para_apagar, inplace=True)
                                    df_export.replace(r'^\s*$', np.nan, regex=True, inplace=True)
                                    df_export.dropna(axis=1, how='all', inplace=True)
                                    df_export.fillna('', inplace=True)

                                    csv_texto = df_export.to_csv(index=False, sep=';', encoding='utf-8-sig')
                                    ui.download(csv_texto.encode('utf-8-sig'), 'Resultados_Repositorio_SofiaFeldman.csv')
                                # --- BARRA DE RESULTADOS ---
                                with ui.row().classes('w-full justify-between items-center mb-4 border-b border-slate-200 pb-2'):
                                    ui.label(f'{len(resultados_encontrados)} documento(s) encontrado(s)').classes('text-lg font-bold text-slate-700')
                                    ui.button('Exportar CSV', icon='file_download', on_click=exportar_resultados).classes('bg-slate-200 hover:bg-slate-300 text-slate-700 text-sm font-bold shadow-none rounded-lg px-4 py-1')
                                
                                # --- LAÇO DOS CARTÕES ---
                                for doc in resultados_encontrados:
                                    with ui.card().classes('w-full p-0 bg-white rounded-xl shadow-sm border border-emerald-100 hover:shadow-md transition-all duration-300 overflow-hidden'):
                                        with ui.row().classes('w-full p-5 cursor-pointer hover:bg-emerald-50/30 transition-colors justify-between items-center no-wrap gap-4') as cabecalho:   
                                            with ui.column().classes('flex-grow gap-1'):
                                                with ui.row().classes('gap-2 items-center'):
                                                    ui.label(str(doc.get('TIPO DE DOCUMENTO', ''))).classes('bg-emerald-100 text-emerald-800 text-xs font-bold px-2 py-1 rounded uppercase tracking-wide')
                                                    ui.label(str(doc.get('ANO', ''))).classes('text-sm text-slate-500 font-medium')
                                            
                                                ui.label(str(doc.get('TITULO', 'Sem Título'))).classes('text-lg font-bold text-emerald-900 leading-tight mt-1')
                                                ui.label(str(doc.get('AUTORES', ''))).classes('text-sm text-slate-600')
                                        
                                            with ui.row().classes('shrink-0 items-center gap-4'):
                                                btn_pdf = ui.button('Baixar PDF', icon='picture_as_pdf').classes('bg-emerald-50 text-emerald-700 hover:bg-emerald-700 hover:text-white border border-emerald-200 shadow-none rounded-lg px-4 py-2 transition-colors')
                                            
                                                link_do_arquivo = str(doc.get('LINK PDF', '')).strip()
                                            
                                                if link_do_arquivo:
                                                    link_download = link_do_arquivo
                                                    if 'drive.google.com' in link_do_arquivo and '/d/' in link_do_arquivo:
                                                        match = re.search(r'/d/([a-zA-Z0-9_-]+)', link_do_arquivo)
                                                        if match:
                                                            codigo_arquivo = match.group(1)
                                                            link_download = f"https://drive.google.com/uc?export=download&id={codigo_arquivo}"
                                                
                                                    btn_pdf.on('click.stop', lambda url=link_download: ui.navigate.to(url))
                                                else:
                                                    btn_pdf.props('disable')
                                                    btn_pdf.classes(remove='bg-emerald-50 text-emerald-700 hover:bg-emerald-700 hover:text-white border-emerald-200')
                                                    btn_pdf.classes(add='bg-slate-100 text-slate-400 border-slate-200 cursor-not-allowed')
                                                    btn_pdf.text = 'Sem PDF'
                                                
                                                icone_seta = ui.icon('keyboard_arrow_down', size='2rem', color='slate-400').classes('transition-transform duration-300')

                                        with ui.column().classes('w-full px-6 pb-6 pt-2 bg-slate-50/50 border-t border-slate-100 gap-4') as detalhes:
                                            detalhes.visible = False 
                                            with ui.row().classes('w-full items-start gap-8 flex-wrap'):

                                                revista = str(doc.get('REVISTA', '')).strip()
                                                if revista:
                                                    with ui.row().classes('items-start gap-2'):
                                                        ui.icon('menu_book', size='1.2rem', color='emerald-700')
                                                        with ui.column().classes('gap-0'):
                                                            ui.label('Revista / Periódico').classes('text-[10px] font-bold text-slate-500 uppercase tracking-wider')
                                                            ui.label(revista).classes('text-sm text-slate-800')            
                                                
                                                pesq_vinc = str(doc.get('ORIENTADOR/PESQUISADOR', '')).strip()
                                                if pesq_vinc:
                                                    # Descobre o tipo do documento
                                                    tipo_doc = str(doc.get('TIPO DE DOCUMENTO', '')).upper()
                                                
                                                    # Se for artigo, muda o nome e o ícone
                                                    if 'ARTIGO' in tipo_doc:
                                                        rotulo = 'Pesquisador(a)'
                                                        icone_pesq = 'biotech' # Ícone de ciência/laboratório
                                                    else:
                                                        rotulo = 'Orientador(a)'
                                                        icone_pesq = 'person'  # Ícone de pessoa
                                                    
                                                    with ui.row().classes('items-start gap-2'):
                                                        ui.icon(icone_pesq, size='1.2rem', color='emerald-700')
                                                        with ui.column().classes('gap-0'):
                                                            ui.label(rotulo).classes('text-[10px] font-bold text-slate-500 uppercase tracking-wider')
                                                            ui.label(pesq_vinc).classes('text-sm text-slate-800')

                                                    # --- EXIBIÇÃO DA INSTITUIÇÃO ---
                                                instituicao = str(doc.get('INSTITUIÇÃO', '')).strip()
                                                if instituicao and instituicao.lower() != 'nan':
                                                    with ui.row().classes('w-full items-center gap-2 no-wrap'):
                                                        ui.icon('account_balance', size='1.1rem', color='slate-500')
                                                        ui.label(f'Instituição: {instituicao}').classes('text-sm text-slate-700')
                                                        
                                                chaves = str(doc.get('PALAVRAS-CHAVES', '')).strip()
                                                if chaves:
                                                    with ui.row().classes('items-start gap-2'):
                                                        ui.icon('vpn_key', size='1.2rem', color='emerald-700')
                                                        with ui.column().classes('gap-0'):
                                                            ui.label('Palavras-chave').classes('text-[10px] font-bold text-slate-500 uppercase tracking-wider')
                                                            ui.label(chaves).classes('text-sm text-slate-800')

                                                metodologia = str(doc.get('TIPO DE PESQUISA', '')).strip()
                                                if metodologia:
                                                    with ui.row().classes('items-start gap-2'):
                                                        ui.icon('search', size='1.2rem', color='emerald-700')
                                                        with ui.column().classes('gap-0'):
                                                            ui.label('Metodologia').classes('text-[10px] font-bold text-slate-500 uppercase tracking-wider')
                                                            ui.label(metodologia).classes('text-sm text-slate-800')
                                                        
                                                programa = str(doc.get('PROGRAMA DA POS', '')).strip()
                                                if programa and programa.lower() != 'nenhum':
                                                    with ui.row().classes('items-start gap-2'):
                                                        ui.icon('school', size='1.2rem', color='emerald-700')
                                                        with ui.column().classes('gap-0'):
                                                            ui.label('Programa').classes('text-[10px] font-bold text-slate-500 uppercase tracking-wider')
                                                            ui.label(programa).classes('text-sm text-slate-800')

                                        def criar_acao_toggle(det, icone):
                                            def acao():
                                                det.visible = not det.visible
                                                if det.visible:
                                                    icone.classes(add='rotate-180')
                                                else:
                                                    icone.classes(remove='rotate-180')
                                            return acao
                                        
                                        cabecalho.on('click', criar_acao_toggle(detalhes, icone_seta))
                            else:
                                with ui.column().classes('w-full items-center justify-center p-12 bg-slate-50 border border-red-100 rounded-2xl border-dashed'):
                                    ui.icon('search_off', size='3rem', color='red-300').classes('mb-2')
                                    ui.label('Nenhum documento encontrado.').classes('text-red-500 text-center font-bold')
                
                    except Exception as e:
                        ui.notify(f'Erro técnico: {str(e)}', color='negative')
                    
       

        # ========================================================
        # ABA 3: PROGRAMAS DA PÓS
        # ========================================================
        with ui.tab_panel(tab_programas).classes('p-0 pt-2'):
            ui.label('Nossos Programas de Residência').classes('text-2xl font-bold text-emerald-900 mb-6 px-2')
            
            with ui.row().classes('w-full gap-6'):
                
                # 1. Ginecologia e Obstetrícia
                with ui.card().classes('w-80 p-6 bg-white rounded-2xl shadow-sm border border-emerald-100 hover:shadow-md transition-shadow'):
                    ui.icon('pregnant_woman', color='emerald', size='2rem').classes('mb-2 bg-emerald-50 p-2 rounded-lg')
                    ui.label('Residência Médica em Ginecologia e Obstetrícia').classes('text-lg font-bold text-emerald-900 leading-tight h-14')
                    ui.label('Especialização com foco no cuidado integral à saúde da mulher, gestação, parto e puerpério.').classes('text-sm text-slate-600 mt-2 mb-4 h-16')
                    ui.button('Ver no Site Institucional', icon='open_in_new').props('href="https://sofiafeldman.org.br/residencia-medica-ginecologia-obstetricia/" target="_blank"').classes('w-full bg-emerald-50 text-emerald-900 hover:bg-emerald-100 shadow-none border border-emerald-200 rounded-xl')

                # 2. Neonatologia
                with ui.card().classes('w-80 p-6 bg-white rounded-2xl shadow-sm border border-emerald-100 hover:shadow-md transition-shadow'):
                    ui.icon('child_care', color='emerald', size='2rem').classes('mb-2 bg-emerald-50 p-2 rounded-lg')
                    ui.label('Residência Médica em Neonatologia').classes('text-lg font-bold text-emerald-900 leading-tight h-14')
                    ui.label('Formação avançada no cuidado intensivo e assistência especializada ao recém-nascido.').classes('text-sm text-slate-600 mt-2 mb-4 h-16')
                    ui.button('Ver no Site Institucional', icon='open_in_new').props('href="https://sofiafeldman.org.br/residencia-medica-neonatologia-2/" target="_blank"').classes('w-full bg-emerald-50 text-emerald-900 hover:bg-emerald-100 shadow-none border border-emerald-200 rounded-xl')

                # 3. Enfermagem e Obstetrícia
                with ui.card().classes('w-80 p-6 bg-white rounded-2xl shadow-sm border border-emerald-100 hover:shadow-md transition-shadow'):
                    ui.icon('medical_services', color='emerald', size='2rem').classes('mb-2 bg-emerald-50 p-2 rounded-lg')
                    ui.label('Residência em Enfermagem e Obstetrícia').classes('text-lg font-bold text-emerald-900 leading-tight h-14')
                    ui.label('Qualificação em enfermagem obstétrica para assistência segura e humanizada.').classes('text-sm text-slate-600 mt-2 mb-4 h-16')
                    ui.button('Ver no Site Institucional', icon='open_in_new').props('href="https://sofiafeldman.org.br/residencia-enfermagem-obstetrica-2/" target="_blank"').classes('w-full bg-emerald-50 text-emerald-900 hover:bg-emerald-100 shadow-none border border-emerald-200 rounded-xl')

                # 4. Multiprofissional em Neonatologia
                with ui.card().classes('w-80 p-6 bg-white rounded-2xl shadow-sm border border-emerald-100 hover:shadow-md transition-shadow'):
                    ui.icon('diversity_1', color='emerald', size='2rem').classes('mb-2 bg-emerald-50 p-2 rounded-lg')
                    ui.label('Residência Multiprofissional em Neonatologia').classes('text-lg font-bold text-emerald-900 leading-tight h-14')
                    ui.label('Atuação integrada de diversas categorias profissionais no cuidado intensivo neonatal.').classes('text-sm text-slate-600 mt-2 mb-4 h-16')
                    ui.button('Ver no Site Institucional', icon='open_in_new').props('href="https://sofiafeldman.org.br/residencia-multi-neonatologia/" target="_blank"').classes('w-full bg-emerald-50 text-emerald-900 hover:bg-emerald-100 shadow-none border border-emerald-200 rounded-xl')

        # ========================================================
        # ABA 3: EQUIPE DE ENSINO 
        # ========================================================
        with ui.tab_panel(tab_equipe).classes('p-4 sm:p-6 w-full bg-slate-50/40'):

            # 1. LÊ A ABA DA EQUIPE DE ENSINO DIRETO DO GOOGLE SHEETS
            link_google_xlsx = 'https://docs.google.com/spreadsheets/d/e/2PACX-1vQQG779ehUZitbl1NCLdWpt-nR0QKC9qs80cH13ZYFzIPBevuGt8GDXnb4MafKsGvNKFVwle_AeslQK/pub?output=xlsx'

            def carregar_equipe(url_xlsx):
                try:
                    xls_eq = pd.ExcelFile(url_xlsx)
                    # Encontra automaticamente qualquer aba que contenha "ensino" ou "equipe" no nome
                    aba_eq = next(
                        (s for s in xls_eq.sheet_names if 'ensino' in s.lower() or 'equipe' in s.lower()),
                        None
                    )
                    if not aba_eq:
                        print(f"Aba de Equipe não encontrada. Abas disponíveis: {xls_eq.sheet_names}")
                        return []

                    df_eq = pd.read_excel(xls_eq, sheet_name=aba_eq)
                    df_eq.columns = [str(c).strip().upper() for c in df_eq.columns]
                    df_eq = df_eq.fillna('')
                    if 'NOME' in df_eq.columns:
                        df_eq = df_eq[df_eq['NOME'].astype(str).str.strip() != '']
                    return df_eq.to_dict('records')
                except Exception as e:
                    print(f"Erro ao carregar Equipe de Ensino: {e}")
                    return []

            dados_equipe = carregar_equipe(link_google_xlsx)

            # 2. CABEÇALHO INSTITUCIONAL DA ABA
            with ui.column().classes('w-full max-w-6xl mx-auto mb-8 px-2 gap-1'):
                ui.label(
                    'Profissionais Responsáveis pelo programa de Pós-graduação do HSF.'
                ).classes('text-base font-medium text-emerald-800 max-w-2xl')

            # 3. GRADE DE CARDS DA EQUIPE
            if not dados_equipe:
                ui.label('Nenhum integrante carregado no momento.').classes('text-slate-500 px-2')
            else:
                with ui.row().classes('w-full max-w-6xl mx-auto flex flex-row flex-wrap gap-6 justify-start px-2'):
                    for membro in dados_equipe:
                        nome = str(membro.get('NOME', '')).strip()
                        titulacao = str(membro.get('TITULACAO', '')).strip()
                        cargo = str(membro.get('CARGO', '')).strip()
                        lattes = str(membro.get('LINK LATTES', '')).strip()

                        # Gera as iniciais do nome para o avatar (ex: "Maria Silva" -> "MS")
                        partes = [p for p in nome.split() if len(p) > 2]
                        iniciais = (partes[0][0] + partes[-1][0]).upper() if len(partes) >= 2 else nome[:2].upper()

                        with ui.card().classes(
                            'w-[320px] p-0 bg-white rounded-2xl shadow-sm border border-emerald-100 '
                            'hover:shadow-md hover:-translate-y-0.5 transition-all overflow-hidden flex flex-col'
                        ):
                            # Faixa decorativa superior
                            ui.element('div').classes('w-full h-2 bg-gradient-to-r from-emerald-700 to-teal-500')

                            with ui.column().classes('p-6 w-full flex-grow gap-3'):
                                # Avatar com iniciais + Nome + Cargo
                                with ui.row().classes('w-full items-center no-wrap gap-4'):
                                    with ui.element('div').classes(
                                        'w-14 h-14 rounded-full bg-emerald-50 border border-emerald-200 '
                                        'flex items-center justify-center shrink-0'
                                    ):
                                        ui.label(iniciais).classes('text-lg font-bold text-emerald-800')

                                    with ui.column().classes('gap-1'):
                                        ui.label(nome).classes('text-base font-bold text-slate-800 leading-tight')
                                        if cargo:
                                            ui.label(cargo).classes(
                                                'text-[11px] font-bold px-2.5 py-0.5 rounded-full w-fit '
                                                'bg-emerald-50 text-emerald-800 border border-emerald-200'
                                            )

                                # Titulação
                                if titulacao:
                                    with ui.row().classes('items-center gap-2 mt-2'):
                                        ui.icon('school', size='1.1rem', color='emerald-700')
                                        ui.label(titulacao).classes('text-sm text-slate-600 font-medium')

                                # Rodapé com botão do Currículo Lattes
                                if lattes and lattes.lower() != 'nan':
                                    url_final = lattes if lattes.startswith('http') else f'https://{lattes}'
                                    with ui.row().classes('w-full mt-auto pt-3 border-t border-slate-100'):
                                        ui.button(
                                            'Currículo Lattes',
                                            icon='open_in_new',
                                            on_click=lambda u=url_final: ui.navigate.to(u, new_tab=True)
                                        ).props('flat dense no-caps size=sm').classes('text-emerald-700 font-bold')
       
      
        # ========================================================
        # ABA: PESQUISADORES 
        # ========================================================
        with ui.tab_panel(tab_pesquisadores).classes('p-4 w-full bg-slate-50/30'):
            
            # 1. LÊ AS ABAS DIRETO DO GOOGLE SHEETS (busca flexível pelo nome da aba)
            link_google_xlsx = 'https://docs.google.com/spreadsheets/d/e/2PACX-1vQQG779ehUZitbl1NCLdWpt-nR0QKC9qs80cH13ZYFzIPBevuGt8GDXnb4MafKsGvNKFVwle_AeslQK/pub?output=xlsx'

            def carregar_aba(excel_obj, nome_aba):
                try:
                    df_p = pd.read_excel(excel_obj, sheet_name=nome_aba)
                    df_p.columns = [str(c).strip().upper() for c in df_p.columns]
                    df_p = df_p.fillna('')
                    if 'NOME' in df_p.columns:
                        df_p = df_p[df_p['NOME'].astype(str).str.strip() != '']
                    return df_p.to_dict('records')
                except Exception as e:
                    print(f"Aviso ao carregar aba '{nome_aba}': {e}")
                    return []

            try:
                xls = pd.ExcelFile(link_google_xlsx)
                print("ABAS ENCONTRADAS NA PLANILHA:", xls.sheet_names)

                aba_parc = next((s for s in xls.sheet_names if 'parceiro' in s.lower()), None)
                aba_pesq = next((s for s in xls.sheet_names if 'pesquisador' in s.lower() and 'parceiro' not in s.lower()), None)

                dados_pesquisadores = carregar_aba(xls, aba_pesq) if aba_pesq else []
                dados_parceiros = carregar_aba(xls, aba_parc) if aba_parc else []
            except Exception as e:
                print(f"Erro ao acessar Google Sheets: {e}")
                dados_pesquisadores = []
                dados_parceiros = []

            # 2. CABEÇALHO, BUSCA E FILTRO
            with ui.row().classes('w-full items-center justify-between flex-wrap gap-4 mb-6 px-2'):
                
                with ui.row().classes('items-center flex-wrap gap-3'):
                    busca_pesq = ui.input(placeholder='Buscar por nome, titulação ou formação...').props(
                        'outlined dense clearable rounded bg-color="white"'
                    ).classes('w-72 sm:w-80')
                    with busca_pesq.add_slot('prepend'):
                        ui.icon('search', color='emerald-700')

                    filtro_pesq = ui.toggle(
                        ['Todos', 'Pesquisadores HSF', 'Pesquisadores Parceiros'],
                        value='Todos'
                    ).props('no-caps rounded unelevated toggle-color="emerald-8" color="white" text-color="slate-7"').classes('shadow-sm border border-slate-200')

            # 3. FUNÇÃO PARA DESENHAR CADA CARD
            def criar_card(pesq, parceiro=False):
                borda = 'border-sky-100' if parceiro else 'border-emerald-100'
                avatar_bg = 'sky-50' if parceiro else 'emerald-50'
                avatar_txt = 'sky-700' if parceiro else 'emerald-700'
                tit_txt = 'text-sky-700' if parceiro else 'text-emerald-700'
                badge_cls = 'bg-sky-50 text-sky-700 border border-sky-200' if parceiro else 'bg-emerald-50 text-emerald-700 border border-emerald-200'
                badge_txt = 'Pesquisador Parceiro' if parceiro else 'Pesquisador HSF'
                btn_txt = 'text-sky-700' if parceiro else 'text-emerald-700'

                nome = str(pesq.get('NOME', '')).strip()
                titulacao = str(pesq.get('TITULACAO', '')).strip()
                formacao = str(pesq.get('FORMACAO', '')).strip()
                lattes = str(pesq.get('LINK LATTES', '')).strip()

                with ui.card().classes(f'w-[320px] p-6 bg-white rounded-2xl shadow-sm border {borda} hover:shadow-md transition-all flex flex-col gap-3'):
                    ui.label(badge_txt).classes(f'text-[11px] font-bold px-2.5 py-0.5 rounded-full w-fit {badge_cls}')

                    with ui.row().classes('w-full items-center no-wrap gap-4'):
                        ui.avatar('school', size='3.5rem', color=avatar_bg, text_color=avatar_txt).classes('shrink-0')
                        with ui.column().classes('gap-0'):
                            ui.label(nome).classes('text-base font-bold text-slate-800 leading-tight')
                            if titulacao:
                                ui.label(titulacao).classes(f'text-xs font-bold {tit_txt} uppercase tracking-wide mt-1')

                    if formacao:
                        with ui.row().classes('items-center gap-2 mt-1'):
                            ui.icon('work_outline', size='1.1rem', color='slate-400')
                            ui.label(formacao).classes('text-sm text-slate-600 font-medium')

                    # Botão do Lattes (só aparece se houver link preenchido)
                    if lattes and lattes.lower() != 'nan':
                        url_final = lattes if lattes.startswith('http') else f'https://{lattes}'
                        with ui.row().classes('w-full mt-auto pt-3 border-t border-slate-100'):
                            ui.button(
                                'Currículo Lattes',
                                icon='open_in_new',
                                on_click=lambda u=url_final: ui.navigate.to(u, new_tab=True)
                            ).props('flat dense no-caps size=sm').classes(f'{btn_txt} font-bold')

            # 4. RENDERIZAÇÃO DINÂMICA CONFORME BUSCA E FILTRO
            import unicodedata

            def normalizar(texto):
                return ''.join(
                    c for c in unicodedata.normalize('NFD', str(texto).lower())
                    if unicodedata.category(c) != 'Mn'
                )

            def filtrar_lista(lista, termo):
                if not termo:
                    return lista
                t = normalizar(termo)
                return [
                    p for p in lista
                    if t in normalizar(p.get('NOME', ''))
                    or t in normalizar(p.get('TITULACAO', ''))
                    or t in normalizar(p.get('FORMACAO', ''))
                ]

            @ui.refreshable
            def render_cards():
                escolha = filtro_pesq.value
                termo = (busca_pesq.value or '').strip()

                lista_hsf = filtrar_lista(dados_pesquisadores, termo) if escolha in ('Todos', 'Pesquisadores HSF') else []
                lista_parc = filtrar_lista(dados_parceiros, termo) if escolha in ('Todos', 'Pesquisadores Parceiros') else []

                if not lista_hsf and not lista_parc:
                    with ui.column().classes('w-full items-center py-12 text-slate-500'):
                        ui.icon('search_off', size='2.5rem', color='slate-400')
                        ui.label('Nenhum pesquisador encontrado para essa busca.').classes('text-base font-medium mt-2')
                    return

                if escolha in ('Todos', 'Pesquisadores HSF') and lista_hsf:
                    if escolha == 'Todos':
                        ui.label(f'Pesquisadores do Hospital Sofia Feldman ({len(lista_hsf)})').classes('text-lg font-bold text-slate-700 mb-3 px-2')
                    with ui.row().classes('w-full flex flex-row flex-wrap gap-6 justify-start px-2 mb-8'):
                        for pesq in lista_hsf:
                            criar_card(pesq, parceiro=False)

                if escolha in ('Todos', 'Pesquisadores Parceiros') and lista_parc:
                    if escolha == 'Todos' and lista_hsf:
                        ui.separator().classes('my-4')
                    if escolha == 'Todos':
                        ui.label(f'Pesquisadores Parceiros ({len(lista_parc)})').classes('text-lg font-bold text-slate-700 mb-3 px-2')
                    with ui.row().classes('w-full flex flex-row flex-wrap gap-6 justify-start px-2'):
                        for pesq in lista_parc:
                            criar_card(pesq, parceiro=True)

            filtro_pesq.on_value_change(render_cards.refresh)
            busca_pesq.on_value_change(render_cards.refresh)
            render_cards()
        # ========================================================
        # ABA 6: ENTRE EM CONTATO
        # ========================================================
        with ui.tab_panel(tab_contato).classes('p-0 pt-2'):
            with ui.card().classes('w-full max-w-4xl mx-auto p-4 bg-white rounded-2xl shadow-sm border border-emerald-100 items-center text-center'):
                
                ui.label('Fale Conosco').classes('text-2xl font-bold text-emerald-900 mt-2')
                ui.label('Preencha o formulário abaixo e nossa equipe responderá em breve.').classes('text-sm text-slate-600 mb-4')
                
                # Forma nativa e à prova de falhas de colocar o iframe no NiceGUI
                ui.element('iframe').props(
                    'src="https://docs.google.com/forms/d/e/1FAIpQLScxCJl1CFOL3tOlFTLuvrXm1U0uAqubJsGBbNkgx15uML9Dqw/viewform?embedded=true" '
                    'width="100%" '
                    'height="800" '
                    'frameborder="0"'
                ).classes('w-full bg-transparent')

# Inicialização do Servidor para o Render
port = int(os.environ.get('PORT', 8080))
ui.run(port=port, host='0.0.0.0', title='Repositório Sofia', favicon='logo-sofiafeldman.ico', reload=False)

# --- RODAPÉ COM O LINK DA LGPD ---
# JANELA DE TERMOS E LGPD (abre ao clicar no rodapé)
with ui.dialog() as dialog_lgpd, ui.card().classes('max-w-lg p-6 rounded-2xl'):
    with ui.row().classes('w-full items-center justify-between mb-2'):
        ui.label('Termos de Uso e LGPD').classes('text-lg font-bold text-emerald-900')
        ui.button(icon='close', on_click=dialog_lgpd.close).props('flat round dense color="slate-6"')

    ui.separator().classes('mb-4')

    ui.label(
        'O Repositório Científico Sofia Feldman (RCSF) tem finalidade exclusivamente acadêmica, '
        'científica e institucional, em conformidade com a Lei Geral de Proteção de Dados (Lei nº 13.709/2018 – LGPD).'
    ).classes('text-sm text-slate-700 leading-relaxed mb-3')

    ui.label(
        'Os dados exibidos referem-se apenas à produção científica, titulação e vínculos acadêmicos '
        'de acesso público. Nenhum dado pessoal sensível é exposto ou comercializado. Para solicitações '
        'de atualização ou remoção de informações, entre em contato pelos e-mails institucionais no rodapé.'
    ).classes('text-sm text-slate-600 leading-relaxed mb-4')

    with ui.row().classes('w-full justify-end'):
        ui.button('Fechar', on_click=dialog_lgpd.close).props('unelevated no-caps color="emerald-8"')

# RODAPÉ INSTITUCIONAL (sem cor de fundo + Termos e LGPD + e-mails)
with ui.element('footer').classes('w-full bg-transparent text-slate-700 mt-12 border-t border-slate-200'):
    with ui.row().classes('w-full max-w-6xl mx-auto px-6 py-8 items-start justify-between flex-wrap gap-6'):

        # Identificação do Repositório + Botão Termos e LGPD
        with ui.column().classes('gap-1 max-w-md'):
            ui.label('Repositório Científico Sofia Feldman (RCSF)').classes('text-base font-bold text-slate-800')
            ui.label('Hospital Sofia Feldman • Belo Horizonte, MG').classes('text-xs text-slate-500')

            with ui.row().classes('items-center gap-1 mt-2'):
                ui.icon('verified_user', size='0.95rem', color='emerald-700')
                ui.button(
                    'Termos e LGPD',
                    on_click=dialog_lgpd.open
                ).props('flat dense no-caps size=sm').classes('text-xs font-semibold text-emerald-800 p-0')

        # Contatos (Pós-Graduação e Biblioteca)
        with ui.row().classes('gap-8 flex-wrap'):

            # E-mail da Pós-Graduação
            with ui.column().classes('gap-1'):
                ui.label('Pós-Graduação').classes('text-xs font-bold uppercase tracking-wider text-emerald-800')
                with ui.row().classes('items-center gap-2'):
                    ui.icon('mail', size='1rem', color='emerald-700')
                    ui.link(
                        'posgraduacao@sofiafeldman.org.br',
                        'mailto:posgraduacao@sofiafeldman.org.br'
                    ).classes('text-sm text-slate-700 hover:text-emerald-700 no-underline')

            # E-mail da Biblioteca
            with ui.column().classes('gap-1'):
                ui.label('Biblioteca').classes('text-xs font-bold uppercase tracking-wider text-emerald-800')
                with ui.row().classes('items-center gap-2'):
                    ui.icon('local_library', size='1rem', color='emerald-700')
                    ui.link(
                        'biblioteca@sofiafeldman.org.br',
                        'mailto:biblioteca@sofiafeldman.org.br'
                    ).classes('text-sm text-slate-700 hover:text-emerald-700 no-underline')
