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
    
    def list_available_backups(self) -> List[Tuple[Path, Dict]]:
        """Lista todos os backups disponíveis"""
        print("\n📂 BACKUPS DISPONÍVEIS:")
        
        if not self.backup_base_folder.exists():
            print("❌ Nenhuma pasta de backup encontrada na área de trabalho")
            return []
        
        backups = []
        backup_folders = [f for f in self.backup_base_folder.iterdir() 
                         if f.is_dir() and f.name.startswith("Backup_")]
        
        if not backup_folders:
            print("❌ Nenhum backup encontrado")
            return []
        
        # Ordenar por data (mais recente primeiro)
        backup_folders.sort(key=lambda x: x.name, reverse=True)
        
        for i, backup_folder in enumerate(backup_folders, 1):
            info_file = backup_folder / "backup_info.json"
            
            if info_file.exists():
                try:
                    with open(info_file, 'r', encoding='utf-8') as f:
                        backup_info = json.load(f)
                    
                    # Formatar data
                    created_at = backup_info.get('created_at', 'N/A')
                    if created_at != 'N/A':
                        try:
                            dt = datetime.strptime(created_at, "%Y%m%d_%H%M%S")
                            formatted_date = dt.strftime("%d/%m/%Y às %H:%M:%S")
                        except:
                            formatted_date = created_at
                    else:
                        formatted_date = "Data desconhecida"
                    
                    browsers = backup_info.get('browsers_backed_up', [])
                    total_browsers = backup_info.get('total_browsers', 0)
                    
                    print(f"\n{i}. 📅 {formatted_date}")
                    print(f"   📁 {backup_folder.name}")
                    print(f"   🌐 Navegadores: {total_browsers} ({', '.join(browsers)})")
                    
                    # Calcular tamanho da pasta
                    total_size = sum(f.stat().st_size for f in backup_folder.rglob('*') if f.is_file())
                    size_mb = total_size / (1024 * 1024)
                    print(f"   📦 Tamanho: {size_mb:.1f} MB")
                    
                    backups.append((backup_folder, backup_info))
                    
                except Exception as e:
                    print(f"⚠️  Erro ao ler backup {backup_folder.name}: {str(e)}")
        
        return backups
    
    def select_backup_folder(self) -> Optional[Path]:
        """Permite ao usuário selecionar uma pasta de backup"""
        backups = self.list_available_backups()
        
        if not backups:
            return None
        
        while True:
            try:
                choice = input(f"\nEscolha um backup (1-{len(backups)}) ou 0 para cancelar: ").strip()
                
                if choice == "0":
                    return None
                
                index = int(choice) - 1
                if 0 <= index < len(backups):
                    return backups[index][0]
                else:
                    print(f"❌ Opção inválida. Digite um número entre 1 e {len(backups)}")
                    
            except ValueError:
                print("❌ Digite apenas números")
    
    def restore_chrome_edge_data(self, browser: str, backup_folder: Path, target_path: Optional[Path] = None) -> bool:
        """Restaura dados do Chrome ou Edge"""
        try:
            browser_info = self.browser_paths[browser]
            browser_backup_folder = backup_folder / browser_info["name"]
            
            if not browser_backup_folder.exists():
                print(f"❌ Backup do {browser_info['name']} não encontrado")
                return False
            
            # Verificar se navegador está rodando
            if self.is_browser_running(browser):
                print(f"⚠️  {browser_info['name']} está em execução. Feche o navegador antes da restauração.")
                input("Pressione Enter após fechar o navegador...")
            
            # Usar caminho padrão se não especificado
            if target_path is None:
                target_path = browser_info["data_path"]
            
            # Criar pasta de destino se não existir
            target_path.mkdir(parents=True, exist_ok=True)
            
            # Ler manifest do backup
            manifest_file = browser_backup_folder / "backup_manifest.json"
            if manifest_file.exists():
                with open(manifest_file, 'r', encoding='utf-8') as f:
                    manifest = json.load(f)
                copied_files = manifest.get('copied_files', [])
            else:
                # Se não há manifest, listar todos os arquivos
                copied_files = [str(f.relative_to(browser_backup_folder)) 
                              for f in browser_backup_folder.rglob('*') if f.is_file()]
            
            restored_files = 0
            
            for file_path in copied_files:
                source_file = browser_backup_folder / file_path
                dest_file = target_path / file_path
                
                if source_file.exists():
                    # Criar diretórios se necessário
                    dest_file.parent.mkdir(parents=True, exist_ok=True)
                    
                    # Fazer backup do arquivo existente se houver
                    if dest_file.exists():
                        backup_existing = dest_file.with_suffix(dest_file.suffix + '.backup')
                        shutil.copy2(dest_file, backup_existing)
                    
                    if source_file.is_file():
                        shutil.copy2(source_file, dest_file)
                        restored_files += 1
                    elif source_file.is_dir():
                        if dest_file.exists():
                            shutil.rmtree(dest_file)
                        shutil.copytree(source_file, dest_file)
                        restored_files += 1
            
            print(f"✅ Restauração do {browser_info['name']} concluída ({restored_files} arquivos)")
            return True
            
        except Exception as e:
            print(f"❌ Erro na restauração do {browser}: {str(e)}")
            return False
    
    def restore_firefox_data(self, backup_folder: Path, target_path: Optional[Path] = None) -> bool:
        """Restaura dados do Firefox"""
        try:
            firefox_info = self.browser_paths["firefox"]
            firefox_backup_folder = backup_folder / firefox_info["name"]
            
            if not firefox_backup_folder.exists():
                print("❌ Backup do Firefox não encontrado")
                return False
            
            # Verificar se Firefox está rodando
            if self.is_browser_running("firefox"):
                print("⚠️  Firefox está em execução. Feche o navegador antes da restauração.")
                input("Pressione Enter após fechar o Firefox...")
            
            # Usar caminho padrão se não especificado
            if target_path is None:
                target_path = firefox_info["data_path"]
            
            # Criar pasta de perfis se não existir
            target_path.mkdir(parents=True, exist_ok=True)
            
            # Restaurar cada perfil
            profile_folders = [p for p in firefox_backup_folder.iterdir() 
                             if p.is_dir() and not p.name.startswith('.')]
            
            restored_profiles = 0
            
            for profile_backup in profile_folders:
                profile_name = profile_backup.name
                profile_target = target_path / profile_name
                
                # Ler manifest do perfil
                manifest_file = profile_backup / "backup_manifest.json"
                if manifest_file.exists():
                    with open(manifest_file, 'r', encoding='utf-8') as f:
                        manifest = json.load(f)
                    copied_files = manifest.get('copied_files', [])
                else:
                    copied_files = [str(f.relative_to(profile_backup)) 
                                  for f in profile_backup.rglob('*') if f.is_file()]
                
                # Criar pasta do perfil
                profile_target.mkdir(parents=True, exist_ok=True)
                
                restored_files = 0
                
                for file_path in copied_files:
                    if file_path == "backup_manifest.json":
                        continue
                        
                    source_item = profile_backup / file_path
                    dest_item = profile_target / file_path
                    
                    if source_item.exists():
                        # Criar diretórios se necessário
                        dest_item.parent.mkdir(parents=True, exist_ok=True)
                        
                        # Fazer backup do arquivo existente se houver
                        if dest_item.exists():
                            backup_existing = dest_item.with_suffix(dest_item.suffix + '.backup')
                            if dest_item.is_file():
                                shutil.copy2(dest_item, backup_existing)
                            else:
                                shutil.copytree(dest_item, backup_existing, dirs_exist_ok=True)
                        
                        if source_item.is_file():
                            shutil.copy2(source_item, dest_item)
                            restored_files += 1
                        elif source_item.is_dir():
                            if dest_item.exists():
                                shutil.rmtree(dest_item)
                            shutil.copytree(source_item, dest_item)
                            restored_files += 1
                
                print(f"   ✅ Perfil {profile_name}: {restored_files} arquivos restaurados")
                restored_profiles += 1
            
            print(f"✅ Restauração do Firefox concluída ({restored_profiles} perfis)")
            return True
            
        except Exception as e:
            print(f"❌ Erro na restauração do Firefox: {str(e)}")
            return False
    
    def restore_from_backup(self) -> bool:
        """Restaura dados de um backup selecionado"""
        print("\n🔄 RESTAURAR DO BACKUP")
        
        # Selecionar backup
        backup_folder = self.select_backup_folder()
        if not backup_folder:
            print("❌ Nenhum backup selecionado")
            return False
        
        # Ler informações do backup
        info_file = backup_folder / "backup_info.json"
        if not info_file.exists():
            print("❌ Arquivo de informações do backup não encontrado")
            return False
        
        with open(info_file, 'r', encoding='utf-8') as f:
            backup_info = json.load(f)
        
        browsers_in_backup = backup_info.get('browsers_backed_up', [])
        print(f"\n📋 Navegadores no backup: {', '.join(browsers_in_backup)}")
        
        # Opções de restauração
        print("\n🔄 OPÇÕES DE RESTAURAÇÃO:")
        print("1. 📦 Restaurar Tudo (Recomendado)")
        print("2. 🎯 Restauração Seletiva")
        print("3. ❌ Cancelar")
        
        choice = input("\nEscolha uma opção (1-3): ").strip()
        
        if choice == "3":
            return False
        
        # Avisos importantes
        print("\n⚠️  IMPORTANTE:")
        print("   • Feche todos os navegadores antes de continuar")
        print("   • Os dados atuais serão substituídos")
        print("   • Uma cópia de segurança dos dados atuais será criada")
        
        if input("\nDeseja continuar? (s/n): ").lower() != 's':
            print("❌ Restauração cancelada")
            return False
        
        successful_restores = []
        
        if choice == "1":
            # Restaurar tudo
            browser_mapping = {
                "Google Chrome": "chrome",
                "Microsoft Edge": "edge", 
                "Mozilla Firefox": "firefox"
            }
            
            for browser_name in browsers_in_backup:
                browser_key = browser_mapping.get(browser_name)
                if browser_key:
                    print(f"\n🔄 Restaurando {browser_name}...")
                    
                    if browser_key == "firefox":
                        success = self.restore_firefox_data(backup_folder)
                    else:
                        success = self.restore_chrome_edge_data(browser_key, backup_folder)
                    
                    if success:
                        successful_restores.append(browser_name)
        
        elif choice == "2":
            # Restauração seletiva
            print("\n🎯 RESTAURAÇÃO SELETIVA:")
            for i, browser_name in enumerate(browsers_in_backup, 1):
                if input(f"   {i}. Restaurar {browser_name}? (s/n): ").lower().startswith('s'):
                    browser_mapping = {
                        "Google Chrome": "chrome",
                        "Microsoft Edge": "edge", 
                        "Mozilla Firefox": "firefox"
                    }
                    
                    browser_key = browser_mapping.get(browser_name)
                    if browser_key:
                        print(f"\n🔄 Restaurando {browser_name}...")
                        
                        if browser_key == "firefox":
                            success = self.restore_firefox_data(backup_folder)
                        else:
                            success = self.restore_chrome_edge_data(browser_key, backup_folder)
                        
                        if success:
                            successful_restores.append(browser_name)
        
        # Relatório final
        print(f"\n✅ Restauração concluída!")
        print(f"🔢 Navegadores restaurados: {len(successful_restores)} de {len(browsers_in_backup)}")
        
        if successful_restores:
            print(f"✅ Sucesso: {', '.join(successful_restores)}")
            print("\n📋 PRÓXIMOS PASSOS:")
            print("   1. Abra os navegadores para verificar se tudo está funcionando")
            print("   2. Verifique se suas senhas, favoritos e extensões foram restaurados")
            print("   3. Se algo não funcionou, os arquivos originais têm backup (.backup)")
        
        return len(successful_restores) > 0
    
    def extra_tools_menu(self):
        """Menu de ferramentas extras"""
        while True:
            print("\n🛠️  FERRAMENTAS EXTRAS:")
            print("1. 📊 Informações do Sistema")
            print("2. 🔍 Verificar Navegadores Instalados") 
            print("3. 🧹 Limpar Backups Antigos")
            print("4. 📦 Compactar Backup Existente")
            print("5. 📋 Exportar Lista de Extensões")
            print("6. 🔙 Voltar ao Menu Principal")
            
            choice = input("\nEscolha uma opção (1-6): ").strip()
            
            if choice == "1":
                self.show_system_info()
            elif choice == "2":
                self.check_browsers_status()
            elif choice == "3":
                self.clean_old_backups()
            elif choice == "4":
                self.compress_existing_backup()
            elif choice == "5":
                self.export_extensions_list()
            elif choice == "6":
                break
            else:
                print("❌ Opção inválida. Tente novamente.")
            
            if choice != "6":
                input("\nPressione Enter para continuar...")
    
    def show_system_info(self):
        """Mostra informações do sistema"""
        print("\n📊 INFORMAÇÕES DO SISTEMA:")
        print(f"🖥️  Sistema: {platform.platform()}")
        print(f"👤 Usuário: {os.getlogin()}")
        print(f"🏠 Pasta Home: {Path.home()}")
        print(f"🖥️  Desktop: {self.desktop_path}")
        print(f"📁 Pasta Backups: {self.backup_base_folder}")
        
        # Verificar espaço em disco
        try:
            import shutil
            total, used, free = shutil.disk_usage(self.desktop_path)
            free_gb = free / (1024**3)
            total_gb = total / (1024**3)
            print(f"💾 Espaço livre: {free_gb:.1f} GB de {total_gb:.1f} GB")
        except:
            print("💾 Não foi possível verificar espaço em disco")
    
    def check_browsers_status(self):
        """Verifica status dos navegadores"""
        print("\n🔍 STATUS DOS NAVEGADORES:")
        
        for browser, info in self.browser_paths.items():
            print(f"\n🌐 {info['name']}:")
            
            # Verificar se está instalado
            if browser == "firefox":
                installed = info["data_path"].exists() and any(info["data_path"].iterdir())
            else:
                installed = info["data_path"].exists()
            
            if installed:
                print("   ✅ Instalado")
                print(f"   📁 Dados: {info['data_path']}")
                
                # Verificar se está rodando
                if self.is_browser_running(browser):
                    print("   🔴 Em execução")
                else:
                    print("   ⚪ Parado")
                
                # Verificar tamanho dos dados
                try:
                    if info["data_path"].exists():
                        total_size = sum(f.stat().st_size for f in info["data_path"].rglob('*') if f.is_file())
                        size_mb = total_size / (1024**2)
                        print(f"   📦 Tamanho: {size_mb:.1f} MB")
                except:
                    print("   📦 Tamanho: Não calculado")
            else:
                print("   ❌ Não instalado")
    
    def clean_old_backups(self):
        """Remove backups antigos"""
        print("\n🧹 LIMPAR BACKUPS ANTIGOS:")
        
        if not self.backup_base_folder.exists():
            print("❌ Nenhuma pasta de backup encontrada")
            return
        
        backup_folders = [f for f in self.backup_base_folder.iterdir() 
                         if f.is_dir() and f.name.startswith("Backup_")]
        
        if len(backup_folders) <= 1:
            print("✅ Apenas 1 backup encontrado. Nada para limpar.")
            return
        
        # Ordenar por data (mais antigos primeiro)
        backup_folders.sort(key=lambda x: x.name)
        
        print(f"📊 Total de backups: {len(backup_folders)}")
        print("💡 Dica: Mantenha pelo menos 2-3 backups recentes")
        
        try:
            keep_count = int(input("\nQuantos backups mais recentes manter? (padrão: 3): ") or "3")
            
            if keep_count >= len(backup_folders):
                print("✅ Todos os backups serão mantidos")
                return
            
            to_delete = backup_folders[:-keep_count] if keep_count > 0 else backup_folders
            
            print(f"\n🗑️  Backups que serão removidos ({len(to_delete)}):")
            for folder in to_delete:
                # Calcular tamanho
                try:
                    total_size = sum(f.stat().st_size for f in folder.rglob('*') if f.is_file())
                    size_mb = total_size / (1024**2)
                    print(f"   📁 {folder.name} ({size_mb:.1f} MB)")
                except:
                    print(f"   📁 {folder.name}")
            
            if input(f"\nConfirmar remoção de {len(to_delete)} backups? (s/n): ").lower() == 's':
                removed = 0
                freed_space = 0
                
                for folder in to_delete:
                    try:
                        # Calcular espaço liberado
                        folder_size = sum(f.stat().st_size for f in folder.rglob('*') if f.is_file())
                        freed_space += folder_size
                        
                        # Remover pasta
                        shutil.rmtree(folder)
                        removed += 1
                        print(f"✅ Removido: {folder.name}")
                    except Exception as e:
                        print(f"❌ Erro ao remover {folder.name}: {str(e)}")
                
                freed_mb = freed_space / (1024**2)
                print(f"\n✅ Limpeza concluída:")
                print(f"   📊 Backups removidos: {removed}")
                print(f"   💾 Espaço liberado: {freed_mb:.1f} MB")
            else:
                print("❌ Operação cancelada")
                
        except ValueError:
            print("❌ Número inválido")
    
    def compress_existing_backup(self):
        """Compacta um backup existente"""
        print("\n📦 COMPACTAR BACKUP EXISTENTE:")
        
        backup_folder = self.select_backup_folder()
        if not backup_folder:
            return
        
        zip_file = backup_folder.with_suffix('.zip')
        
        if zip_file.exists():
            if input(f"⚠️  Arquivo {zip_file.name} já existe. Substituir? (s/n): ").lower() != 's':
                return
        
        try:
            print(f"📦 Compactando {backup_folder.name}...")
            
            with zipfile.ZipFile(zip_file, 'w', zipfile.ZIP_DEFLATED) as zipf:
                for file in backup_folder.rglob('*'):
                    if file.is_file():
                        zipf.write(file, file.relative_to(backup_folder))
            
            # Verificar tamanhos
            original_size = sum(f.stat().st_size for f in backup_folder.rglob('*') if f.is_file())
            compressed_size = zip_file.stat().st_size
            
            original_mb = original_size / (1024**2)
            compressed_mb = compressed_size / (1024**2)
            compression_ratio = (1 - compressed_size/original_size) * 100
            
            print(f"✅ Compactação concluída:")
            print(f"   📁 Original: {original_mb:.1f} MB")
            print(f"   📦 Compactado: {compressed_mb:.1f} MB")
            print(f"   📈 Economia: {compression_ratio:.1f}%")
            print(f"   💾 Arquivo: {zip_file}")
            
            if input("\n🗑️  Remover pasta original após compactação? (s/n): ").lower() == 's':
                shutil.rmtree(backup_folder)
                print("✅ Pasta original removida")
                
        except Exception as e:
            print(f"❌ Erro na compactação: {str(e)}")
    
    def export_extensions_list(self):
        """Exporta lista de extensões instaladas"""
        print("\n📋 EXPORTAR LISTA DE EXTENSÕES:")
        
        extensions_found = False
        export_data = {
            "export_date": datetime.now().isoformat(),
            "browsers": {}
        }
        
        for browser, info in self.browser_paths.items():
            if browser == "firefox":
                continue  # Firefox tem estrutura diferente, implementar depois
            
            extensions_path = info["data_path"] / "Default" / "Extensions"
            
            if extensions_path.exists():
                extensions = []
                
                for ext_folder in extensions_path.iterdir():
                    if ext_folder.is_dir() and len(ext_folder.name) == 32:  # ID da extensão
                        # Procurar arquivo manifest.json
                        for version_folder in ext_folder.iterdir():
                            manifest_file = version_folder / "manifest.json"
                            if manifest_file.exists():
                                try:
                                    with open(manifest_file, 'r', encoding='utf-8') as f:
                                        manifest = json.load(f)
                                    
                                    extension_info = {
                                        "id": ext_folder.name,
                                        "name": manifest.get("name", "Desconhecido"),
                                        "version": manifest.get("version", "N/A"),
                                        "description": manifest.get("description", ""),
                                    }
                                    extensions.append(extension_info)
                                    break
                                except:
                                    continue
                
                if extensions:
                    extensions_found = True
                    export_data["browsers"][info["name"]] = extensions
                    print(f"🌐 {info['name']}: {len(extensions)} extensões encontradas")
        
        if not extensions_found:
            print("❌ Nenhuma extensão encontrada nos navegadores")
            return
        
        # Salvar arquivo de exportação
        export_file = self.desktop_path / "lista_extensoes_navegador.json"
        
        try:
            with open(export_file, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            print(f"\n✅ Lista exportada para: {export_file}")
            
            # Mostrar resumo
            total_extensions = sum(len(exts) for exts in export_data["browsers"].values())
            print(f"📊 Total de extensões: {total_extensions}")
            
            for browser, extensions in export_data["browsers"].items():
                print(f"\n🌐 {browser} ({len(extensions)} extensões):")
                for ext in extensions[:5]:  # Mostrar apenas as primeiras 5
                    print(f"   • {ext['name']} v{ext['version']}")
                if len(extensions) > 5:
                    print(f"   ... e mais {len(extensions) - 5}")
                    
        except Exception as e:
            print(f"❌ Erro ao exportar: {str(e)}")
    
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
    print("   Versão: 1.0 | Criado para migração de dados")
    print("=" * 60)
    
    backup_restore = BrowserBackupRestore()
    
    # Verificar se há backups disponíveis na primeira execução
    backup_folders = []
    if backup_restore.backup_base_folder.exists():
        backup_folders = [f for f in backup_restore.backup_base_folder.iterdir() 
                         if f.is_dir() and f.name.startswith("Backup_")]
    
    # Mostrar estatísticas se há backups
    if backup_folders:
        total_backups = len(backup_folders)
        latest_backup = max(backup_folders, key=lambda x: x.name)
        print(f"💾 {total_backups} backup(s) encontrado(s) | Mais recente: {latest_backup.name}")
    
    while True:
        print("\n📋 MENU PRINCIPAL:")
        print("1. 💾 Criar Backup Completo")
        print("2. 🔄 Restaurar do Backup")
        print("3. 📂 Listar Backups Disponíveis")
        print("4. 🛠️  Ferramentas Extras")
        print("5. ❌ Sair")
        
        choice = input("\nEscolha uma opção (1-5): ").strip()
        
        if choice == "1":
            backup_restore.create_full_backup()
            
        elif choice == "2":
            backup_restore.restore_from_backup()
            
        elif choice == "3":
            backup_restore.list_available_backups()
            
        elif choice == "4":
            backup_restore.extra_tools_menu()
            
        elif choice == "5":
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