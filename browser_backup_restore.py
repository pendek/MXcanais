#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Backup e Restauração de Navegadores Windows
Suporta: Chrome, Edge, Firefox
Funcionalidades: Backup completo e restauração para máquina nova
"""

import os
import sys
import shutil
import json
import sqlite3
import platform
from pathlib import Path
from datetime import datetime
import zipfile
import argparse
from typing import Dict, List, Optional, Tuple
import subprocess

class BrowserBackupRestore:
    def __init__(self):
        self.system = platform.system()
        if self.system != "Windows":
            print("❌ Este script foi desenvolvido para Windows.")
            sys.exit(1)
            
        self.desktop_path = Path.home() / "Desktop"
        self.backup_base_folder = self.desktop_path / "Browser_Backups"
        self.supported_browsers = ["chrome", "edge", "firefox"]
        
        # Caminhos dos navegadores no Windows
        self.browser_paths = {
            "chrome": {
                "data_path": Path.home() / "AppData/Local/Google/Chrome/User Data",
                "executable": "chrome.exe",
                "name": "Google Chrome"
            },
            "edge": {
                "data_path": Path.home() / "AppData/Local/Microsoft/Edge/User Data", 
                "executable": "msedge.exe",
                "name": "Microsoft Edge"
            },
            "firefox": {
                "data_path": Path.home() / "AppData/Roaming/Mozilla/Firefox/Profiles",
                "executable": "firefox.exe", 
                "name": "Mozilla Firefox"
            }
        }
        
    def create_backup_folder(self) -> Path:
        """Cria pasta de backup na área de trabalho com timestamp"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_folder = self.backup_base_folder / f"Backup_{timestamp}"
        backup_folder.mkdir(parents=True, exist_ok=True)
        
        # Criar arquivo de informações do backup
        info_file = backup_folder / "backup_info.json"
        backup_info = {
            "created_at": timestamp,
            "system": platform.platform(),
            "user": os.getlogin(),
            "browsers_backed_up": []
        }
        
        with open(info_file, 'w', encoding='utf-8') as f:
            json.dump(backup_info, f, indent=2, ensure_ascii=False)
            
        return backup_folder
    
    def detect_installed_browsers(self) -> List[str]:
        """Detecta quais navegadores estão instalados"""
        installed = []
        
        for browser, info in self.browser_paths.items():
            if browser == "firefox":
                # Firefox tem estrutura diferente
                if info["data_path"].exists() and any(info["data_path"].iterdir()):
                    installed.append(browser)
            else:
                # Chrome e Edge
                if info["data_path"].exists():
                    installed.append(browser)
                    
        return installed
    
    def is_browser_running(self, browser: str) -> bool:
        """Verifica se o navegador está em execução"""
        executable = self.browser_paths[browser]["executable"]
        try:
            result = subprocess.run(['tasklist'], capture_output=True, text=True)
            return executable.lower() in result.stdout.lower()
        except:
            return False
    
    def backup_chrome_edge_data(self, browser: str, backup_folder: Path) -> bool:
        """Faz backup dos dados do Chrome ou Edge"""
        try:
            browser_info = self.browser_paths[browser]
            source_path = browser_info["data_path"]
            browser_backup_folder = backup_folder / browser_info["name"]
            browser_backup_folder.mkdir(exist_ok=True)
            
            if not source_path.exists():
                print(f"❌ Pasta de dados do {browser_info['name']} não encontrada")
                return False
                
            # Verificar se navegador está rodando
            if self.is_browser_running(browser):
                print(f"⚠️  {browser_info['name']} está em execução. Feche o navegador para backup completo.")
                input("Pressione Enter após fechar o navegador...")
            
            # Arquivos importantes para backup
            important_files = [
                "Default/Bookmarks",           # Favoritos
                "Default/Bookmarks.bak",       # Backup dos favoritos
                "Default/Login Data",          # Senhas salvas
                "Default/Web Data",            # Dados web (autofill, etc)
                "Default/Preferences",         # Configurações
                "Default/Secure Preferences",  # Configurações seguras
                "Default/History",             # Histórico
                "Default/Cookies",             # Cookies
                "Default/Extensions",          # Extensões
                "Local State"                  # Estado local
            ]
            
            copied_files = []
            
            for file_path in important_files:
                source_file = source_path / file_path
                dest_file = browser_backup_folder / file_path
                
                if source_file.exists():
                    # Criar diretórios se necessário
                    dest_file.parent.mkdir(parents=True, exist_ok=True)
                    
                    if source_file.is_file():
                        shutil.copy2(source_file, dest_file)
                        copied_files.append(file_path)
                    elif source_file.is_dir():
                        shutil.copytree(source_file, dest_file, dirs_exist_ok=True)
                        copied_files.append(file_path)
            
            # Salvar lista de arquivos copiados
            manifest_file = browser_backup_folder / "backup_manifest.json"
            manifest = {
                "browser": browser_info["name"],
                "backup_date": datetime.now().isoformat(),
                "copied_files": copied_files,
                "source_path": str(source_path)
            }
            
            with open(manifest_file, 'w', encoding='utf-8') as f:
                json.dump(manifest, f, indent=2, ensure_ascii=False)
            
            print(f"✅ Backup do {browser_info['name']} concluído ({len(copied_files)} arquivos)")
            return True
            
        except Exception as e:
            print(f"❌ Erro no backup do {browser}: {str(e)}")
            return False
    
    def backup_firefox_data(self, backup_folder: Path) -> bool:
        """Faz backup dos dados do Firefox"""
        try:
            firefox_info = self.browser_paths["firefox"]
            profiles_path = firefox_info["data_path"]
            firefox_backup_folder = backup_folder / firefox_info["name"]
            firefox_backup_folder.mkdir(exist_ok=True)
            
            if not profiles_path.exists():
                print(f"❌ Pasta de perfis do Firefox não encontrada")
                return False
            
            # Verificar se Firefox está rodando
            if self.is_browser_running("firefox"):
                print(f"⚠️  Firefox está em execução. Feche o navegador para backup completo.")
                input("Pressione Enter após fechar o Firefox...")
            
            # Encontrar perfis do Firefox
            profiles = [p for p in profiles_path.iterdir() if p.is_dir() and not p.name.startswith('.')]
            
            if not profiles:
                print("❌ Nenhum perfil do Firefox encontrado")
                return False
            
            copied_profiles = []
            
            for profile_dir in profiles:
                profile_name = profile_dir.name
                profile_backup = firefox_backup_folder / profile_name
                profile_backup.mkdir(exist_ok=True)
                
                # Arquivos importantes do Firefox
                important_files = [
                    "bookmarks.html",          # Favoritos exportados
                    "places.sqlite",           # Favoritos e histórico
                    "logins.json",            # Senhas
                    "key4.db",                # Chave mestra das senhas
                    "prefs.js",               # Configurações
                    "user.js",                # Configurações personalizadas
                    "cookies.sqlite",         # Cookies
                    "extensions.json",        # Lista de extensões
                    "addons.json",           # Dados dos addons
                    "extensions",            # Pasta de extensões
                    "chrome"                 # Customizações de interface
                ]
                
                copied_files = []
                
                for file_path in important_files:
                    source_item = profile_dir / file_path
                    dest_item = profile_backup / file_path
                    
                    if source_item.exists():
                        if source_item.is_file():
                            shutil.copy2(source_item, dest_item)
                            copied_files.append(file_path)
                        elif source_item.is_dir():
                            shutil.copytree(source_item, dest_item, dirs_exist_ok=True)
                            copied_files.append(file_path)
                
                # Salvar manifest do perfil
                profile_manifest = profile_backup / "backup_manifest.json"
                manifest = {
                    "profile_name": profile_name,
                    "backup_date": datetime.now().isoformat(),
                    "copied_files": copied_files,
                    "source_path": str(profile_dir)
                }
                
                with open(profile_manifest, 'w', encoding='utf-8') as f:
                    json.dump(manifest, f, indent=2, ensure_ascii=False)
                
                copied_profiles.append(profile_name)
            
            print(f"✅ Backup do Firefox concluído ({len(copied_profiles)} perfis)")
            return True
            
        except Exception as e:
            print(f"❌ Erro no backup do Firefox: {str(e)}")
            return False
    
    def create_full_backup(self) -> Optional[Path]:
        """Cria backup completo de todos os navegadores detectados"""
        print("🔍 Detectando navegadores instalados...")
        installed_browsers = self.detect_installed_browsers()
        
        if not installed_browsers:
            print("❌ Nenhum navegador suportado encontrado (Chrome, Edge, Firefox)")
            return None
        
        print(f"✅ Navegadores encontrados: {', '.join([self.browser_paths[b]['name'] for b in installed_browsers])}")
        
        # Criar pasta de backup
        backup_folder = self.create_backup_folder()
        print(f"📁 Pasta de backup criada: {backup_folder}")
        
        successful_backups = []
        
        # Fazer backup de cada navegador
        for browser in installed_browsers:
            print(f"\n📋 Iniciando backup do {self.browser_paths[browser]['name']}...")
            
            if browser == "firefox":
                success = self.backup_firefox_data(backup_folder)
            else:
                success = self.backup_chrome_edge_data(browser, backup_folder)
            
            if success:
                successful_backups.append(browser)
        
        # Atualizar arquivo de informações
        info_file = backup_folder / "backup_info.json"
        with open(info_file, 'r', encoding='utf-8') as f:
            backup_info = json.load(f)
        
        backup_info["browsers_backed_up"] = [self.browser_paths[b]['name'] for b in successful_backups]
        backup_info["total_browsers"] = len(successful_backups)
        
        with open(info_file, 'w', encoding='utf-8') as f:
            json.dump(backup_info, f, indent=2, ensure_ascii=False)
        
        # Criar arquivo zip do backup (opcional)
        if input("\n💾 Deseja criar um arquivo ZIP do backup? (s/n): ").lower().startswith('s'):
            zip_file = backup_folder.parent / f"{backup_folder.name}.zip"
            with zipfile.ZipFile(zip_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file in backup_folder.rglob('*'):
                    if file.is_file():
                        zipf.write(file, file.relative_to(backup_folder.parent))
            print(f"📦 Arquivo ZIP criado: {zip_file}")
        
        print(f"\n✅ Backup concluído com sucesso!")
        print(f"📁 Localização: {backup_folder}")
        print(f"🔢 Navegadores: {len(successful_backups)} de {len(installed_browsers)}")
        
        return backup_folder

def main():
    """Função principal do script"""
    print("=" * 60)
    print("🔄 BACKUP E RESTAURAÇÃO DE NAVEGADORES WINDOWS")
    print("   Suporte: Chrome, Edge, Firefox")
    print("=" * 60)
    
    backup_restore = BrowserBackupRestore()
    
    while True:
        print("\n📋 MENU PRINCIPAL:")
        print("1. 💾 Criar Backup Completo")
        print("2. 🔄 Restaurar do Backup")
        print("3. 📂 Listar Backups Disponíveis")
        print("4. ❌ Sair")
        
        choice = input("\nEscolha uma opção (1-4): ").strip()
        
        if choice == "1":
            backup_restore.create_full_backup()
            
        elif choice == "2":
            print("🔄 Funcionalidade de restauração será implementada em breve...")
            
        elif choice == "3":
            print("📂 Funcionalidade de listagem será implementada em breve...")
            
        elif choice == "4":
            print("👋 Saindo... Até logo!")
            break
            
        else:
            print("❌ Opção inválida. Tente novamente.")
        
        input("\nPressione Enter para continuar...")

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n👋 Script interrompido pelo usuário. Até logo!")
    except Exception as e:
        print(f"\n❌ Erro inesperado: {str(e)}")
        input("Pressione Enter para sair...")