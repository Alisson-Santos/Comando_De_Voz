import speech_recognition as sr
import pyautogui
import os
import subprocess
import ctypes
import tkinter as tk
import threading


# Ocultar a janela do console
ctypes.windll.user32.ShowWindow(ctypes.windll.kernel32.GetConsoleWindow(), 0)


GATILHOS = ["iniciar", "fechar", "desligar", "reiniciar", "abrir ndesk",

            ]

APLICATIVOS = {
    "bloco de notas": "notepad.exe",
    "calculadora": "calc.exe",
    "ndesk": r"C:\Program Files (x86)\AnyDesk\AnyDesk.exe",
    "visual studio": r"C:\Users\Usuario\AppData\Local\Programs\Microsoft VS Code\Code.exe",
    "menu iniciar": pyautogui.press('win'),
    "robô": r"C:\Users\aliss\PycharmProjects\RobotradeAndromeda 1.0\andromeda 3.7"

}

# Mapeamento de comandos de voz para teclas do PyAutoGUI
ACOES_TECLADO = {
    "menu iniciar": ["win"],
    "mudar de janela": ["alt", "tab"],
    "fechar janela": ["alt", "f4"],
    "mostrar área de trabalho": ["win", "d"],
    "copiar": ["ctrl", "c"],
    "colar": ["ctrl", "v"]
}

# Função para ouvir e reconhecer a voz


def ouvir_comando():
    reconhecedor = sr.Recognizer()

    with sr.Microphone() as source:
        print("Aguarde... .")
        reconhecedor.adjust_for_ambient_noise(source, duration=1)
        print("Pode falar agora!")

        try:
            audio = reconhecedor.listen(source)
            comando = reconhecedor.recognize_google(audio, language='pt-BR')
            print(f"Você disse: {comando}")
            return comando.lower()
        except sr.UnknownValueError:
            print("Não entendi o que você disse.")
            return ""
        except sr.RequestError:
            print("Erro ao conectar ao serviço de reconhecimento.")
            return ""

# Extração de gatilho e frase seguinte


def pegar_gatilho(comando):
    for gatilho in GATILHOS:
        if comando == gatilho:
            return gatilho, ""
        if comando.startswith(gatilho + " "):
            return gatilho, comando[len(gatilho):].strip()
    return None, comando

# Inicia um programa usando a frase após o gatilho


def iniciar_programa(frase):
    if not frase:
        print("Diga o que deseja iniciar após 'iniciar'.")
        return

    if frase in APLICATIVOS:
        comando = APLICATIVOS[frase]
    else:
        comando = frase

    print(f"Tentando iniciar: {comando}")
    try:
        if os.path.exists(comando):
            os.startfile(comando)
            return
        subprocess.Popen(comando, shell=True)
    except Exception as e:
        print(f"Não foi possível iniciar '{frase}': {e}")

# Fecha um programa usando a frase após o gatilho


def fechar_programa(frase):
    if not frase:
        print("Diga o que deseja fechar após 'fechar'.")
        return

    if frase in APLICATIVOS:
        exe = APLICATIVOS[frase]
        print(f"Tentando fechar: {exe}")
        try:
            subprocess.run(["taskkill", "/f", "/im", exe], check=True)
            print(f"Fechado: {frase}")
        except subprocess.CalledProcessError:
            print(f"Não foi possível fechar '{frase}' ou não estava aberto.")
    else:
        print(f"Programa '{frase}' não está no mapeamento para fechar.")

# Função para executar a ação baseada no comando


def executar_acao(comando):
    # 1. Verifica se é uma ação de teclado (atalhos)
    if comando in ACOES_TECLADO:
        teclas = ACOES_TECLADO[comando]
        print(f"Executando atalho: {comando}")
        if len(teclas) > 1:
            pyautogui.hotkey(*teclas)  # Para combinações como Alt+Tab
        else:
            pyautogui.press(teclas[0])  # Para teclas únicas como Win
        return

    # 2. Mantém sua lógica de Gatilhos (iniciar/fechar)
    gatilho, frase = pegar_gatilho(comando)

    if gatilho == "iniciar":
        iniciar_programa(frase)
        return

    if gatilho == "fechar":
        if frase:
            fechar_programa(frase)
        else:
            pyautogui.hotkey('alt', 'f4')
        return

    # 3. Comandos de sistema
    if "desligar" in comando:
        print("Executando: Desligar o computador")
        os.system("shutdown /s /t 1")
        return

    print("Comando não reconhecido.")


# Janela Principal do App
if __name__ == "__main__":
    root = tk.Tk()
    root.title("Comando de Voz")

    listening = False

    status_label = tk.Label(root, text="Status: Parado")
    status_label.pack()

    def start_listening():
        global listening
        listening = True
        status_label.config(text="Status: Ouvindo")
        thread = threading.Thread(target=listen_loop)
        thread.start()

    def pause_listening():
        global listening
        listening = False
        status_label.config(text="Status: Parado")

    def listen_loop():
        while listening:
            comando_voz = ouvir_comando()
            if comando_voz:
                executar_acao(comando_voz)

    start_button = tk.Button(root, text="Iniciar", command=start_listening)
    start_button.pack()

    pause_button = tk.Button(root, text="Pausar", command=pause_listening)
    pause_button.pack()

    root.mainloop()
