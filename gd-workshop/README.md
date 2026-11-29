# Warsztat Geometry Dash 2.2

Pamięć projektu do użycia w nowej rozmowie. Zacznij od osobnych kopii dwóch eksportów. A dostarcza dekoracji, B dostarcza grywalnego layoutu. Zachowaj oba oryginały.

## Narzędzia

- Python 3 i biblioteka standardowa obsługują XML, gzip, Base64, ZIP i analizę rekordów. Lokalny inspect_level.py czyta pojedyncze poziomy w dwóch formatach używanych w tym projekcie. Podsumowuje ID, muzykę, grupy i typy bez wypisywania całego k4.
- preview_engine.py, Pillow i NumPy tworzą kadry z eksportu. Podanie katalogu z pasującymi arkuszami UHD .plist/.png poprawia zgodność sprite’ów. Ruch i efekty to przybliżenie. FFmpeg służy do składania klatek i dekodowania nagrań, ffprobe do sprawdzania mediów.
- chromotypia/Chromotypia.zip zawiera źródła w generator/. codec.py i engine.py dostarczają kodek i prymitywy. build.py zapisuje .gdlvl i opakowanie root/dict dla .gmd. presswork.py, castings.py, dies.py i gallery.py pokazują montaż dekoracji do konstrukcji. atmosphere.py i air.py pokazują grupy, kanały i animację. score_hits.py wykorzystuje SciPy, NumPy i FFmpeg do analizy nagrania. hits.json i local-paths.json dotyczą wyłącznie Chromotypii.
- analyze_reference.py, validate.py i check_simulator.py w katalogu głównym to wcześniejsze przykłady audytu. silk-and-cinder/validate.py, timing.py i validation/find_route.py pokazują testy odtwarzania i prób czasowych. Nie przenoś zakodowanych tam nazw plików, wyników testów ani współrzędnych na nowe levele.
- silk-and-cinder/tools/simulator zawiera wersję gd-levelgen użytą w projekcie, bazę objects_2.2081.json i symulator Python/C++ (kompilator C++ dla szybkiego solvera). PYTHONPATH powinien wskazywać ten katalog. Porównuj aktywne kolizje, położenia, tryby, prędkości i mechanikę triggerów. Nie traktuj samych liczników obiektów jako dowodu równoważności.
- Do niezależnego odczytu .gdlvl używaliśmy Node.js i gdlvl.js; do weryfikacji właściwości także G.js, GMD-API, kodu GDShare i podręcznika edytora. Git i GitHub CLI służyły do wersjonowania i publikowania zatwierdzonych rezultatów.

Źródła: [gdlvl.js](https://github.com/MegaCode111REAL/gdlvl.js), [gd-levelgen](https://github.com/kholkink/gd-levelgen), [GDShare](https://github.com/HJfod/GDShare-mod), [GMD-API](https://github.com/HJfod/GMD-API), [G.js](https://github.com/g-js-api/G.js), [podręcznik RobTop](https://www.robtopgames.com/files/GDEditor.pdf).

## Start od czystego checkoutu

```sh
git clone https://github.com/JayJayAkaJigsaw/drowned-meridian.git
cd drowned-meridian
python gd-workshop/inspect_level.py /path/A.gmd
python gd-workshop/inspect_level.py /path/B.gdlvl
python gd-workshop/inspect_level.py /path/B.gdlvl --crop 120 160 --out podglad.png
unzip -q chromotypia/Chromotypia.zip 'generator/*' -d /tmp/gd-tools
```

## Przenoszenie dekoracji

1. Zrób inwentarz kompletnych motywów A, w tym grup podrzędnych, pivotów, spawnów, kolejności rysowania, kanałów kopiujących kolor, alpha, pulse i move. Rozpoznaj wspólne grupy fizyki i grafiki. Sama flaga NoTouch, typ ID lub numer warstwy nie wystarczą do klasyfikacji.
2. Utwórz mapę wolnych ID w B. Właściwości zależą od typu triggera (np. pole 51 to grupa lub kanał). Mapuj referencje według schematu. Oddziel lokalne efekty dekoracji od globalnych efektów B i sprawdź specjalne kanały.
3. Umieszczaj całe zespoły w lokalnych współrzędnych platformy B, z poprawnym obrotem, skalą, odbiciem i pivotem. Części zachowują przesunięcie względem korpusu podczas ruchu. Dopasuj długość i rytm do B, także po zmianach prędkości. Nowe skiny są niekolizyjne. Zachowaj oryginalne mechaniki B.
4. Wykonaj własny mały adapter transferu dla A i B. Repo zawiera narzędzia składowe oraz przykłady autorskich generatorów. Nie ma uniwersalnego automatycznego rozdzielania dekoracji od gameplayu.
5. Zapisz oba eksporty i odczytaj je ponownie. Porównaj ich k4, zależności grup i fizykę z B; powtórz te same wejścia w reprezentatywnych miejscach w obu wersjach. Obejrzyj kadry startu, przejść, lotu i mety. Opisz ograniczenia symulacji i zakres testów w grze.
