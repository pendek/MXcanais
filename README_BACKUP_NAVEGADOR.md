# 🔄 Script de Backup e Restauração de Navegadores Windows

## 📋 Descrição
Este script permite fazer backup completo e restauração de dados dos navegadores Windows, incluindo favoritos, senhas, extensões e configurações. Perfeito para migrar dados para uma máquina nova!

## 🌐 Navegadores Suportados
- **Google Chrome** - Favoritos, senhas, extensões, configurações
- **Microsoft Edge** - Favoritos, senhas, extensões, configurações  
- **Mozilla Firefox** - Favoritos, senhas, extensões, perfis completos

## ✨ Funcionalidades

### 💾 Backup Completo
- ✅ Favoritos/marcadores
- ✅ Senhas salvas (criptografadas)
- ✅ Extensões instaladas
- ✅ Configurações e preferências
- ✅ Histórico de navegação
- ✅ Cookies
- ✅ Dados de autopreenchimento

### 🔄 Restauração Inteligente
- 🎯 Restauração completa ou seletiva
- 🛡️ Backup automático dos dados existentes
- 🔍 Detecção de navegadores em execução
- 📋 Verificação de integridade dos dados

### 📁 Organização
- 📅 Backups organizados por data/hora
- 📦 Opção de compressão ZIP
- 📊 Informações detalhadas dos backups
- 🗂️ Pasta criada automaticamente na área de trabalho

## 🚀 Como Usar

### Pré-requisitos
- ✅ Sistema Windows (7, 8, 10, 11)
- ✅ Python 3.7+ instalado
- ✅ Navegadores fechados durante backup/restauração

### Executando o Script

1. **Download do Script**
   ```bash
   # Baixar o arquivo browser_backup_restore.py
   ```

2. **Executar via Python**
   ```bash
   python browser_backup_restore.py
   ```

3. **Ou criar executável (.exe)**
   ```bash
   pip install pyinstaller
   pyinstaller --onefile --console browser_backup_restore.py
   ```

### Menu Principal
```
📋 MENU PRINCIPAL:
1. 💾 Criar Backup Completo
2. 🔄 Restaurar do Backup  
3. 📂 Listar Backups Disponíveis
4. ❌ Sair
```

## 📁 Estrutura dos Backups

```
Desktop/Browser_Backups/
├── Backup_20231201_143022/
│   ├── backup_info.json          # Informações do backup
│   ├── Google Chrome/
│   │   ├── Default/
│   │   │   ├── Bookmarks         # Favoritos
│   │   │   ├── Login Data        # Senhas
│   │   │   ├── Extensions/       # Extensões
│   │   │   └── Preferences       # Configurações
│   │   └── backup_manifest.json  # Lista de arquivos
│   ├── Microsoft Edge/
│   │   └── (estrutura similar)
│   └── Mozilla Firefox/
│       ├── profile1.default/
│       └── profile2.dev/
```

## ⚠️ Avisos Importantes

### Antes do Backup
- 🔴 **Feche todos os navegadores** antes de executar
- 💾 Alguns arquivos podem estar bloqueados se navegador estiver aberto
- 📝 O backup inclui senhas criptografadas (seguras)

### Antes da Restauração
- 🔴 **Feche todos os navegadores** antes de restaurar
- 💾 Dados atuais serão substituídos (com backup automático)
- 🔄 Recomendado testar em máquina virtual primeiro

### Senhas e Segurança
- 🔐 Senhas são copiadas no formato criptografado original
- 🔑 Chaves de criptografia são específicas do usuário/máquina
- ⚠️ Senhas podem não funcionar em máquina diferente (limitação do Windows)

## 🛠️ Solução de Problemas

### Erro: "Navegador em execução"
**Solução:** Feche completamente o navegador e tente novamente

### Erro: "Permissão negada"
**Solução:** Execute como administrador

### Senhas não funcionam após restauração
**Causa:** Chaves de criptografia diferentes entre máquinas
**Solução:** Re-importar senhas manualmente ou usar gerenciador de senhas

### Backup muito grande
**Solução:** Use opção de compressão ZIP ou exclua histórico

### Extensões não funcionam
**Causa:** Algumas extensões precisam ser reativadas
**Solução:** Reative as extensões manualmente no navegador

## 📊 Exemplo de Uso

### 1. Criar Backup (Máquina Antiga)
```
🔍 Detectando navegadores instalados...
✅ Navegadores encontrados: Google Chrome, Microsoft Edge

📁 Pasta de backup criada: Desktop/Browser_Backups/Backup_20231201_143022

📋 Iniciando backup do Google Chrome...
✅ Backup do Google Chrome concluído (25 arquivos)

📋 Iniciando backup do Microsoft Edge...  
✅ Backup do Microsoft Edge concluído (18 arquivos)

💾 Deseja criar um arquivo ZIP do backup? (s/n): s
📦 Arquivo ZIP criado: Backup_20231201_143022.zip

✅ Backup concluído com sucesso!
```

### 2. Restaurar Backup (Máquina Nova)
```
📂 BACKUPS DISPONÍVEIS:

1. 📅 01/12/2023 às 14:30:22
   📁 Backup_20231201_143022
   🌐 Navegadores: 2 (Google Chrome, Microsoft Edge)
   📦 Tamanho: 45.2 MB

Escolha um backup (1-1) ou 0 para cancelar: 1

🔄 OPÇÕES DE RESTAURAÇÃO:
1. 📦 Restaurar Tudo (Recomendado)
2. 🎯 Restauração Seletiva
3. ❌ Cancelar

Escolha uma opção (1-3): 1

🔄 Restaurando Google Chrome...
✅ Restauração do Google Chrome concluída (25 arquivos)

🔄 Restaurando Microsoft Edge...
✅ Restauração do Microsoft Edge concluída (18 arquivos)

✅ Restauração concluída!
🔢 Navegadores restaurados: 2 de 2
```

## 🔧 Personalização

### Modificar Navegadores Suportados
Edite o dicionário `browser_paths` na classe `BrowserBackupRestore`

### Alterar Local de Backup
Modifique a variável `backup_base_folder` no construtor

### Adicionar Novos Tipos de Dados
Extend the `important_files` lists in backup functions

## 📞 Suporte

### Issues Conhecidos
- Senhas do Chrome/Edge podem não funcionar em máquina diferente
- Algumas extensões precisam reativação manual
- Firefox funciona melhor para migração entre máquinas

### Dicas de Migração
1. **Para senhas**: Use Google Password Manager ou similar
2. **Para extensões**: Anote lista de extensões e reinstale
3. **Para favoritos**: Sempre funciona perfeitamente
4. **Para configurações**: Maioria funciona, algumas podem precisar reconfiguração

## 📄 Licença
Script livre para uso pessoal e educacional.

---

**💡 Dica:** Faça backup regularmente e teste a restauração antes de precisar!