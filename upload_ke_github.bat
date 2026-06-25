@echo off
echo =======================================================
echo MEMUAT NAIK PROJEK AEGIS KE GITHUB (ieyrfan)
echo =======================================================
echo.
echo Sila pastikan anda telah mencipta repositori kosong bernama 
echo "aegis-cyber-dashboard" di GitHub.com sebelum meneruskan!
echo.
pause

git add .
git commit -m "Update README & Code"
git push -u origin master

echo.
echo =======================================================
echo PROSES SELESAI! Sila semak profil GitHub anda.
echo =======================================================
pause
