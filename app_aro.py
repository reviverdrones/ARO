import streamlit as st
from fpdf import FPDF
from datetime import datetime

# --- CONFIGURAÇÃO DA PÁGINA ---
st.set_page_config(page_title="Gerador ARO Profissional", layout="wide", page_icon="🚁")

# --- CLASSE PARA O PDF ---
class PDF(FPDF):
    def header(self):
        # Logo ou Título
        self.set_font('Arial', 'B', 14)
        self.cell(0, 10, 'ARO - ANÁLISE DE RISCO OPERACIONAL', 0, 1, 'C')
        self.set_font('Arial', 'I', 8)
        self.cell(0, 5, 'Conforme RBAC-E nº 94 (ANAC) e ICA 100-40 (DECEA)', 0, 1, 'C')
        self.ln(10)

    def footer(self):
        self.set_y(-15)
        self.set_font('Arial', 'I', 8)
        self.cell(0, 10, f'Página {self.page_no()}', 0, 0, 'C')

    def chapter_title(self, label):
        self.set_font('Arial', 'B', 10)
        self.set_fill_color(230, 230, 230)
        self.cell(0, 8, label, 1, 1, 'L', 1)
        self.ln(2)

    def chapter_body(self, text):
        self.set_font('Arial', '', 9)
        self.multi_cell(0, 5, text)
        self.ln()

# --- INTERFACE DO DASHBOARD (STREAMLIT) ---

st.title("🚁 Sistema de Gestão de Risco Operacional")
st.markdown("Gere documentos ARO em conformidade com a legislação brasileira.")

# Sidebar para Cadastros (Banco de Dados Simulado)
with st.sidebar:
    st.header("🗃️ Cadastros Recorrentes")
    
    st.subheader("Dados do Piloto/Empresa")
    piloto_nome = st.text_input("Nome do Piloto/Razão Social", "Seu Nome Completo")
    piloto_registro = st.text_input("Registro SISANT/ANAC", "PP-000000000")
    piloto_cpf = st.text_input("CPF/CNPJ", "000.000.000-00")
    
    st.subheader("Dados da Aeronave")
    drone_modelo = st.text_input("Modelo do Drone", "DJI Mini 3 Pro")
    drone_serial = st.text_input("Número de Série", "1581F45...")
    drone_peso = st.number_input("Peso Máximo de Decolagem (g)", value=249)

# Área Principal - Detalhes da Missão
col1, col2 = st.columns(2)

with col1:
    st.markdown("### 📍 Detalhes da Operação")
    local_voo = st.text_input("Localização (Endereço/Coords)", "Av. Ville Roy, Boa Vista - RR")
    data_voo = st.date_input("Data do Voo", datetime.now())
    hora_inicio = st.time_input("Início Previsto", datetime.strptime("08:00", "%H:%M"))
    hora_fim = st.time_input("Término Previsto", datetime.strptime("10:00", "%H:%M"))

with col2:
    st.markdown("### ⚙️ Parâmetros de Voo")
    altura_max = st.slider("Altura Máxima (Pés/AGL)", 0, 400, 120)
    raio_max = st.slider("Raio Máximo (Metros)", 0, 1000, 500)
    tipo_voo = st.selectbox("Tipo de Operação", ["VLOS (Visada Direta)", "E-VLOS (Observadores)", "BVLOS (Além do Alcance - Requer Aut.)"])
    area_terceiros = st.checkbox("Área isolada de terceiros?", value=True)

st.markdown("---")
st.markdown("### ⚠️ Matriz de Riscos e Mitigação")

# Seleção de Riscos (Checklist)
riscos_padrao = {
    "Falha de Link C2": "Configurar RTH (Return to Home) para altura segura. Manter antenas posicionadas.",
    "Bateria Crítica": "Monitorar telemetria. Pousar com 20% de carga restante.",
    "Invasão de Terceiros": "Isolar área de pouso com cones. Utilizar observador auxiliar.",
    "Perda de GPS (Modo ATTI)": "Treinamento do piloto em voo manual. Manter VLOS rigoroso.",
    "Colisão com Obstáculos": "Vistoria prévia do local. Definir altura de retorno superior ao obstáculo mais alto.",
    "Vento Forte / Chuva": "Consultar REDEMET/Apps. Não decolar com ventos acima do manual do drone."
}

riscos_selecionados = st.multiselect(
    "Selecione os riscos aplicáveis a esta operação:",
    list(riscos_padrao.keys()),
    default=list(riscos_padrao.keys())[:4]
)

# Campo para riscos extras
obs_adicionais = st.text_area("Observações ou Riscos Adicionais", "Voo realizado em área urbana com ciência dos moradores próximos.")

# --- BOTÃO DE GERAR PDF ---
if st.button("📄 Gerar Documento ARO (PDF)", type="primary"):
    
    # Criação do PDF
    pdf = PDF()
    pdf.add_page()
    
    # 1. Dados Cadastrais
    pdf.chapter_title("1. DADOS DA OPERAÇÃO")
    dados_op = (
        f"PILOTO/OPERADOR: {piloto_nome} | CPF/CNPJ: {piloto_cpf}\n"
        f"REGISTRO ANAC: {piloto_registro}\n"
        f"AERONAVE: {drone_modelo} (Peso: {drone_peso}g) | S/N: {drone_serial}\n"
        f"LOCAL: {local_voo}\n"
        f"DATA: {data_voo.strftime('%d/%m/%Y')} | HORÁRIO: {hora_inicio.strftime('%H:%M')} às {hora_fim.strftime('%H:%M')}\n"
        f"ALTURA MÁX: {altura_max}ft | RAIO: {raio_max}m | TIPO: {tipo_voo}"
    )
    pdf.chapter_body(dados_op)

    # 2. Fundamentação Legal
    pdf.chapter_title("2. FUNDAMENTAÇÃO LEGAL E CONFORMIDADE")
    texto_legal = (
        "Esta operação está em conformidade com:\n"
        "- LEI 7.565 (CBA): Responsabilidade do comandante sobre a operação.\n"
        "- RBAC-E nº 94 (ANAC): Requisitos gerais para aeronaves não tripuladas de uso civil.\n"
        "- ICA 100-40 (DECEA): Acesso ao Espaço Aéreo Brasileiro por RPAS.\n"
        "- ANATEL: Equipamento operando em frequência homologada.\n"
        "O piloto declara que a operação não sobrevoará áreas proibidas (No-Fly Zones) ou áreas de segurança sem a devida autorização."
    )
    pdf.chapter_body(texto_legal)

    # 3. Análise de Riscos
    pdf.chapter_title("3. GERENCIAMENTO DE RISCO E SEGURANÇA")
    
    # Cabeçalho da Tabela
    pdf.set_font('Arial', 'B', 8)
    pdf.cell(60, 6, "PERIGO IDENTIFICADO", 1, 0, 'C')
    pdf.cell(30, 6, "NÍVEL RISCO", 1, 0, 'C')
    pdf.cell(100, 6, "AÇÃO MITIGADORA (BARREIRA)", 1, 1, 'C')
    
    pdf.set_font('Arial', '', 8)
    for risco in riscos_selecionados:
        mitigacao = riscos_padrao[risco]
        pdf.cell(60, 6, risco, 1)
        pdf.cell(30, 6, "TOLERÁVEL", 1, 0, 'C') # Simplificado
        pdf.cell(100, 6, mitigacao[:65], 1, 1) # Trunca texto longo para caber na linha
    
    pdf.ln(5)
    pdf.multi_cell(0, 5, f"OBSERVAÇÕES: {obs_adicionais}")
    pdf.ln()

    # 4. Assinatura
    pdf.ln(20)
    pdf.cell(0, 5, "_"*60, 0, 1, 'C')
    pdf.cell(0, 5, f"{piloto_nome}", 0, 1, 'C')
    pdf.cell(0, 5, "Piloto em Comando", 0, 1, 'C')

    # Salvar em memória para download
    pdf_content = pdf.output(dest='S').encode('latin-1')
    
    st.success("ARO Gerada com Sucesso!")
    st.download_button(
        label="📥 Baixar PDF Assinado",
        data=pdf_content,
        file_name=f"ARO_{data_voo}_{piloto_nome.split()[0]}.pdf",
        mime="application/pdf"
    )