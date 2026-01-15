import pandas as pd
import glob
import os

# --- CONFIGURAÇÕES ---
caminho_pasta = r"C:\Users\Leonardo\Downloads\Dados_Gov"

# --- CARREGAR DADOS ---
arquivos_encontrados = glob.glob(os.path.join(caminho_pasta, "*.csv"))
print(f"📂 Arquivos encontrados: {len(arquivos_encontrados)}")

lista_tabelas = []
for arquivo in arquivos_encontrados:
    try:
        print(f"Lendo: {os.path.basename(arquivo)}...")
        df_temp = pd.read_csv(arquivo, sep=';', encoding='latin-1', on_bad_lines='skip')
        lista_tabelas.append(df_temp)
    except Exception as e:
        print(f"❌ Erro em {arquivo}: {e}")

if lista_tabelas:
    df = pd.concat(lista_tabelas, ignore_index=True)
    print(f"✅ Tabela unificada com {len(df)} linhas.")
else:
    print("❌ Nenhum arquivo lido.")
    exit()

# --- LIMPEZA DE DADOS ---
def limpar_dinheiro(valor):
    if isinstance(valor, str):
        limpo = valor.replace('R$', '').replace(' ', '').replace('.', '').replace(',', '.')
        try:
            return float(limpo)
        except:
            return 0.0
    return valor

print("🧹 Realizando limpeza dos valores...")
colunas_de_valor = [col for col in df.columns if 'Valor' in col]

for coluna in colunas_de_valor:
    df[coluna] = df[coluna].apply(limpar_dinheiro)

# --- ANÁLISE ---
def formatar_brasileiro(valor):
    return f"{valor:,.2f}".replace(',', 'X').replace('.', ',').replace('X', '.')

coluna_principal = colunas_de_valor[0]

# 1. Top Órgãos
print("\n🏆 TOP 5 ÓRGÃOS (MAIORES GASTOS):")
top_orgaos = df.groupby('Nome Órgão Superior')[coluna_principal].sum().sort_values(ascending=False)
print(top_orgaos.head(5).apply(formatar_brasileiro))

# 2. Gastos por Mês
coluna_data = 'Ano e mês do lançamento'
if coluna_data in df.columns:
    print("\n📅 GASTOS TOTAIS POR MÊS:")
    gastos_mes = df.groupby(coluna_data)[coluna_principal].sum()
    print(gastos_mes.apply(formatar_brasileiro))

# --- EXPORTAÇÃO ---
compression_opts = dict(method='zip', archive_name='dados_analisados.csv')  
df.to_csv('dados_analisados.zip', sep=';', encoding='utf-8-sig', index=False, compression=compression_opts)
print("\n📁 Arquivo salvo como 'dados_analisados.zip")