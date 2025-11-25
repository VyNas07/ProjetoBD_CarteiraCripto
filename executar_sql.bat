@echo off
echo ========================================
echo   EXECUTANDO SCRIPT SQL NO MYSQL
echo ========================================
echo.
echo Este script vai criar:
echo - Database wallet_homolog
echo - Usuario wallet_api_homolog
echo - Todas as 6 tabelas do sistema
echo - Popular tabela MOEDA com 5 moedas
echo.
echo Digite a senha do usuario root do MySQL quando solicitado
echo.
pause

"C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p < "sql\DDL_Carteira_Digital.sql"

if %errorlevel% == 0 (
    echo.
    echo ========================================
    echo   SCRIPT EXECUTADO COM SUCESSO!
    echo ========================================
    echo.
    echo Verificando as tabelas criadas...
    echo.
    "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p -e "USE wallet_homolog; SHOW TABLES; SELECT * FROM moeda;"
) else (
    echo.
    echo ========================================
    echo   ERRO AO EXECUTAR O SCRIPT!
    echo ========================================
)

echo.
pause
