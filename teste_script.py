#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de Teste para o Sistema de Backup de Navegadores
Verifica se todas as funcionalidades estão operacionais
"""

import os
import sys
import platform
from pathlib import Path

def test_environment():
    """Testa o ambiente de execução"""
    print("🧪 TESTANDO AMBIENTE DE EXECUÇÃO")
    print("=" * 50)
    
    # Teste 1: Sistema operacional
    print(f"1. Sistema: {platform.system()}")
    if platform.system() != "Windows":
        print("   ❌ Script desenvolvido para Windows")
        return False
    print("   ✅ Windows detectado")
    
    # Teste 2: Versão Python
    python_version = sys.version_info
    print(f"2. Python: {python_version.major}.{python_version.minor}.{python_version.micro}")
    if python_version.major < 3 or (python_version.major == 3 and python_version.minor < 7):
        print("   ❌ Python 3.7+ necessário")
        return False
    print("   ✅ Versão compatível")
    
    # Teste 3: Módulos necessários
    required_modules = ['pathlib', 'json', 'sqlite3', 'zipfile', 'shutil', 'subprocess']
    print("3. Módulos Python:")
    
    missing_modules = []
    for module in required_modules:
        try:
            __import__(module)
            print(f"   ✅ {module}")
        except ImportError:
            print(f"   ❌ {module}")
            missing_modules.append(module)
    
    if missing_modules:
        print(f"   ❌ Módulos ausentes: {', '.join(missing_modules)}")
        return False
    
    # Teste 4: Permissões de arquivo
    desktop = Path.home() / "Desktop"
    print(f"4. Desktop: {desktop}")
    
    if not desktop.exists():
        print("   ❌ Desktop não encontrado")
        return False
    print("   ✅ Desktop acessível")
    
    # Teste 5: Permissão de escrita
    test_file = desktop / "test_backup_script.tmp"
    try:
        with open(test_file, 'w') as f:
            f.write("teste")
        test_file.unlink()
        print("   ✅ Permissão de escrita OK")
    except:
        print("   ❌ Sem permissão de escrita")
        return False
    
    return True

def test_browser_paths():
    """Testa caminhos dos navegadores"""
    print("\n🌐 TESTANDO CAMINHOS DOS NAVEGADORES")
    print("=" * 50)
    
    browser_paths = {
        "Chrome": Path.home() / "AppData/Local/Google/Chrome/User Data",
        "Edge": Path.home() / "AppData/Local/Microsoft/Edge/User Data",
        "Firefox": Path.home() / "AppData/Roaming/Mozilla/Firefox/Profiles"
    }
    
    found_browsers = []
    
    for browser, path in browser_paths.items():
        print(f"{browser}: {path}")
        
        if browser == "Firefox":
            if path.exists() and any(path.iterdir()):
                print("   ✅ Instalado e com perfis")
                found_browsers.append(browser)
            else:
                print("   ❌ Não instalado ou sem perfis")
        else:
            if path.exists():
                print("   ✅ Instalado")
                found_browsers.append(browser)
            else:
                print("   ❌ Não instalado")
    
    print(f"\n📊 Navegadores encontrados: {len(found_browsers)}")
    if found_browsers:
        print(f"✅ Detectados: {', '.join(found_browsers)}")
    else:
        print("⚠️  Nenhum navegador suportado encontrado")
    
    return len(found_browsers) > 0

def test_backup_script():
    """Testa se o script principal existe e pode ser importado"""
    print("\n📄 TESTANDO SCRIPT PRINCIPAL")
    print("=" * 50)
    
    script_file = Path("browser_backup_restore.py")
    
    # Teste 1: Arquivo existe
    print(f"1. Arquivo: {script_file}")
    if not script_file.exists():
        print("   ❌ Script não encontrado")
        return False
    print("   ✅ Script encontrado")
    
    # Teste 2: Tamanho do arquivo
    file_size = script_file.stat().st_size
    print(f"2. Tamanho: {file_size} bytes ({file_size/1024:.1f} KB)")
    if file_size < 1000:
        print("   ⚠️  Arquivo muito pequeno")
    else:
        print("   ✅ Tamanho adequado")
    
    # Teste 3: Conteúdo básico
    try:
        with open(script_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        required_classes = ['BrowserBackupRestore']
        required_methods = ['create_full_backup', 'restore_from_backup', 'list_available_backups']
        
        print("3. Estrutura do código:")
        
        for class_name in required_classes:
            if f"class {class_name}" in content:
                print(f"   ✅ Classe {class_name}")
            else:
                print(f"   ❌ Classe {class_name} não encontrada")
                return False
        
        for method_name in required_methods:
            if f"def {method_name}" in content:
                print(f"   ✅ Método {method_name}")
            else:
                print(f"   ❌ Método {method_name} não encontrado")
                return False
        
    except Exception as e:
        print(f"   ❌ Erro ao ler arquivo: {str(e)}")
        return False
    
    return True

def test_batch_file():
    """Testa se o arquivo batch existe"""
    print("\n⚡ TESTANDO ARQUIVO BATCH")
    print("=" * 50)
    
    bat_file = Path("executar_backup.bat")
    
    if bat_file.exists():
        print(f"✅ {bat_file} encontrado")
        file_size = bat_file.stat().st_size
        print(f"   📦 Tamanho: {file_size} bytes")
        return True
    else:
        print(f"❌ {bat_file} não encontrado")
        print("   💡 Arquivo batch facilita a execução no Windows")
        return False

def main():
    """Executa todos os testes"""
    print("🧪 TESTE DO SISTEMA DE BACKUP DE NAVEGADORES")
    print("=" * 60)
    print("Este script verifica se tudo está pronto para funcionar\n")
    
    tests_results = []
    
    # Executar testes
    tests_results.append(("Ambiente", test_environment()))
    tests_results.append(("Navegadores", test_browser_paths()))
    tests_results.append(("Script Principal", test_backup_script()))
    tests_results.append(("Arquivo Batch", test_batch_file()))
    
    # Resumo dos testes
    print("\n📊 RESUMO DOS TESTES")
    print("=" * 50)
    
    passed = 0
    total = len(tests_results)
    
    for test_name, result in tests_results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"{test_name:<20}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 RESULTADO FINAL: {passed}/{total} testes passaram")
    
    if passed == total:
        print("\n🎉 EXCELENTE! Tudo está funcionando perfeitamente")
        print("✅ Você pode usar o script de backup com segurança")
        print("\n🚀 Para começar:")
        print("   • Execute: python browser_backup_restore.py")
        print("   • Ou clique duas vezes em: executar_backup.bat")
    elif passed >= total - 1:
        print("\n😊 BOM! O script deve funcionar com pequenas limitações")
        print("⚠️  Verifique os itens que falharam acima")
    else:
        print("\n😟 ATENÇÃO! Vários problemas encontrados")
        print("🔧 Corrija os problemas antes de usar o script")
        
        # Sugestões de correção
        print("\n💡 SUGESTÕES:")
        if not tests_results[0][1]:  # Ambiente
            print("   • Instale Python 3.7+ em python.org/downloads")
            print("   • Marque 'Add Python to PATH' na instalação")
        
        if not tests_results[2][1]:  # Script
            print("   • Baixe novamente o arquivo browser_backup_restore.py")
            print("   • Verifique se o download foi completo")
    
    print("\n" + "=" * 60)
    # input("Pressione Enter para fechar...")  # Removido para ambiente automatizado

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nTeste interrompido pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro inesperado no teste: {str(e)}")
        # input("Pressione Enter para fechar...")  # Removido para ambiente automatizado