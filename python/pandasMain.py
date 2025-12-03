import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import pandas as pd
import matplotlib.pyplot as plt

df_global = None  # DataFrame carregado


# ============================================
#  FUNÇÃO PARA CARREGAR CSV COM VÍRGULAS
# ============================================
def carregar_csv():
    global df_global

    caminho = filedialog.askopenfilename(
        title="Selecione o arquivo CSV",
        filetypes=[("CSV files", "*.csv")]
    )

    if not caminho:
        return

    try:
        # Lê tudo como string (por causa de vírgulas como separador decimal)
        df = pd.read_csv(caminho, dtype=str)

        # Converte vírgula decimal para ponto
        for coluna in df.columns:
            df[coluna] = df[coluna].str.replace(",", ".", regex=False)
            df[coluna] = pd.to_numeric(df[coluna], errors="ignore")

        df_global = df
        messagebox.showinfo("Sucesso", "Arquivo carregado com sucesso!")

    except Exception as e:
        messagebox.showerror("Erro", f"Não foi possível ler o CSV:\n{e}")


# ============================================
#  FUNÇÃO PARA GERAR TODOS OS GRÁFICOS
# ============================================
def gerar_graficos_automaticos():
    global df_global
    
    if df_global is None:
        messagebox.showerror("Erro", "Nenhum arquivo CSV carregado!")
        return

    df = df_global.copy()

    # ======== DETECTAR COLUNA TEMPO ========
    nomes_tempo = ["tempo", "tempo (s)", "Tempo", "Tempo (s)"]
    tempo_col = next((c for c in df.columns if c.strip().lower() in [n.lower() for n in nomes_tempo]), None)

    if tempo_col is None:
        messagebox.showerror("Erro", "O arquivo não possui coluna de Tempo!")
        return

    tempo = df[tempo_col].astype(float)

    # ======== DETECTAR COLUNA VELOCIDADE ========
    nomes_vel = ["velocidade", "velocidade (m/s)", "Velocidade", "Velocidade (m/s)"]
    vel_col = next((c for c in df.columns if c.strip().lower() in [n.lower() for n in nomes_vel]), None)

    if vel_col is None:
        messagebox.showerror("Erro", "O arquivo não possui coluna de Velocidade!")
        return

    velocidade = df[vel_col].astype(float)

    # ======== DETECTAR POSIÇÃO OU CALCULAR SE NÃO EXISTIR ========
    nomes_pos = [
        "posição", "posicao", "pos", 
        "posição (m)", "posicao (m)",
        "distancia", "distância", "distância (m)", "distancia (m)"
    ]

    pos_col = next((c for c in df.columns if c.strip().lower() in [n.lower() for n in nomes_pos]), None)

    if pos_col is not None:
        posicao = df[pos_col].astype(float)
    else:
        # ======== CALCULAR POSIÇÃO VIA INTEGRAÇÃO NUMÉRICA ========
        posicao = [0]  # posição inicial = 0
        for i in range(1, len(tempo)):
            dt = tempo[i] - tempo[i-1]
            v_med = (velocidade[i] + velocidade[i-1]) / 2  # integração em trapézios
            posicao.append(posicao[-1] + v_med * dt)
        posicao = pd.Series(posicao)
        pos_col = "Posição (calculada)"

    # ======== CALCULAR ENERGIAS ========
    MASSA = 1.0
    g = 9.8

    energia_cinetica = 0.5 * MASSA * (velocidade ** 2)
    energia_potencial = MASSA * g * posicao

    # ======== GERAR OS 4 GRÁFICOS ========

    # 1) Posição X Tempo
    plt.figure(figsize=(10, 5))
    plt.plot(tempo, posicao)
    plt.xlabel("Tempo (s)")
    plt.ylabel("Posição (m)")
    plt.title("Posição X Tempo")
    plt.grid()
    plt.show()

    # 2) Velocidade X Tempo
    plt.figure(figsize=(10, 5))
    plt.plot(tempo, velocidade)
    plt.xlabel("Tempo (s)")
    plt.ylabel("Velocidade (m/s)")
    plt.title("Velocidade X Tempo")
    plt.grid()
    plt.show()

    # 3) Energia Cinética X Tempo
    plt.figure(figsize=(10, 5))
    plt.plot(tempo, energia_cinetica)
    plt.xlabel("Tempo (s)")
    plt.ylabel("Energia Cinética (J)")
    plt.title("Energia Cinética X Tempo")
    plt.grid()
    plt.show()

    # 4) Energia Potencial Gravitacional X Tempo
    plt.figure(figsize=(10, 5))
    plt.plot(tempo, energia_potencial)
    plt.xlabel("Tempo (s)")
    plt.ylabel("Energia Potencial (J)")
    plt.title("Energia Potencial Gravitacional X Tempo")
    plt.grid()
    plt.show()



# ============================================
#  INTERFACE GRÁFICA TKINTER
# ============================================

janela = tk.Tk()
janela.title("Gerador Automático de Gráficos Físicos")
janela.geometry("400x200")

frame = tk.Frame(janela)
frame.pack(pady=20)

btn_carregar = tk.Button(frame, text="Carregar CSV", width=25, command=carregar_csv)
btn_carregar.pack(pady=10)

btn_graficos = tk.Button(frame, text="Gerar Gráficos", width=25, command=gerar_graficos_automaticos)
btn_graficos.pack(pady=10)

janela.mainloop()
