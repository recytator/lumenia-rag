"""Generator strony gabinetu Lumenia (Cloudflare Pages) z dokumentacji bazy wiedzy.

Użycie (z katalogu web/):  python zbuduj_strone.py

Co robi:
1. Z każdego dokumentu dane/przetworzone/*.md tworzy podstronę public/<slug>.html. Każdy fragment
   z indeksu (np. cennik.md#3) dostaje na podstronie kotwicę #f3 — podział na fragmenty jest liczony
   TĄ SAMĄ funkcją co w indeksuj.py, a zgodność identyfikatorów i sekcji jest sprawdzana asercją.
2. Tworzy stronę główną public/index.html (oferta, cennik, FAQ, gabinet, kontakt — z dokumentów).
3. Zapisuje functions/_lib/indeks.json (fragmenty + embeddingi bge-m3 + adres URL fragmentu na stronie),
   functions/_lib/zabiegi.json i public/dane/karty.json.
Cytowanie [n] w odpowiedzi Lumi prowadzi więc do właściwej sekcji właściwej podstrony.
"""
import html
import json
import re
import sys
from pathlib import Path

WEB = Path(__file__).resolve().parent
KORZEN = WEB.parent
sys.path.insert(0, str(KORZEN))
from indeksuj import podziel_dlugie  # noqa: E402  — ten sam podział co przy budowie indeksu

PUBLIC = WEB / "public"
DANE = KORZEN / "dane"

# --- zdjęcia (Unsplash License: darmowe, także komercyjnie; wczytywane z serwerów Unsplash) ------------
ZDJECIA = {
    "hero": ("1782159981479-5e90597f284a", "Ernesto Samaniego", "https://unsplash.com/photos/91dmB8SHiWc", "Zabieg na twarz w gabinecie"),
    "twarz": ("1570172619644-dfd03ed5d881", "Rosa Rafael", "https://unsplash.com/photos/Pe9IXUuC6QU", "Maska pielęgnacyjna na twarz"),
    "salon": ("1595871151608-bc7abd1caca3", "Atikah Akhtar", "https://unsplash.com/photos/6xlyKFFvufg", "Jasne wnętrze gabinetu z lustrem"),
    "wnetrze": ("1672983666814-a0e43bd3b1b9", "Birk Enwald", "https://unsplash.com/photos/znZXwcHdKwM", "Wnętrze z roślinami"),
    "depilacja": ("1587179790059-5f5d937fb87d", "P Shakoori", "https://unsplash.com/photos/wgSoYEdlVQE", "Gładka skóra nóg"),
    "brwi": ("1542833807-ad5af0977050", "Linh Ha", "https://unsplash.com/photos/nt6KRD9im7A", "Oko i brew z bliska"),
    "rzesy": ("1589710751893-f9a6770ad71b", "Hayley Kim Studios", "https://unsplash.com/photos/sRSRuxkOuzI", "Przedłużanie rzęs w gabinecie"),
    "dlonie": ("1610992015762-45dca7fa3a85", "Chelson Tamares", "https://unsplash.com/photos/vtQHwU4F13s", "Dłoń z jasnoróżowym manicure"),
    "manicure": ("1632345031435-8727f6897d53", "Giorgio Trovato", "https://unsplash.com/photos/gb6gtiTZKB8", "Manicure w gabinecie"),
    "cialo": ("1600334129128-685c5582fd35", "engin akyurt", "https://unsplash.com/photos/SMwCQZWayj0", "Masaż gorącymi kamieniami"),
    "kosmetyki": ("1785581778868-79100f7fe56c", "Henry Davidson", "https://unsplash.com/photos/E30Dik5cHO8", "Kosmetyki pielęgnacyjne na marmurze"),
    "bony": ("1583209814683-c023dd293cc6", "pmv chamara", "https://unsplash.com/photos/dMjkQJs58uo", "Różowe kosmetyki i pędzel"),
    "twarz_zabieg": ("1761718209708-9ab9ba1c7252", "kimia kazemi", "https://unsplash.com/photos/J6Hg_YH2tFk", "Zabieg pielęgnacyjny na twarz"),
    "twarz_relaks": ("1683408640631-2c99fff964d7", "Masum Rahimi", "https://unsplash.com/photos/MGKzomg0Dts", "Relaks podczas zabiegu na twarz"),
    "maska": ("1761718210089-ba3bb5ccb54f", "kimia kazemi", "https://unsplash.com/photos/RbIcMsh0NSk", "Nakładanie maski na twarz"),
    "krem": ("1585945037805-5fd82c2e60b1", "Kelsey Curtis", "https://unsplash.com/photos/kD9qprR6HBI", "Konsystencja kremu"),
    "serum": ("1608571423902-eed4a5ad8108", "Kadarius Seegars", "https://unsplash.com/photos/Mxy5gokl8mE", "Buteleczka serum w świetle"),
    "pipeta": ("1707539160277-e39464517645", "George Dagerotip", "https://unsplash.com/photos/io6vt4rAFo0", "Pipeta z serum"),
    "laser": ("1700760933941-3a06a28fbf47", "Farhad Ibrahimzade", "https://unsplash.com/photos/_A0jYQvTm9M", "Depilacja laserowa nóg"),
    "nogi": ("1773385427685-8d4e9bbdce87", "Sergei Nikulin", "https://unsplash.com/photos/Yx1xt9gMqK4", "Gładkie nogi na jasnej pościeli"),
    "nogi2": ("1661308675370-31455561e15e", "Mathilde Langevin", "https://unsplash.com/photos/PPodmkas_j0", "Gładka skóra nóg"),
    "wosk": ("1777306086161-24e574e9f56b", "Giorgio Trovato", "https://unsplash.com/photos/Hw8JfTIe_fE", "Ciepły wosk"),
    "wosk2": ("1615098270177-e2db45986811", "FlyD", "https://unsplash.com/photos/yg00N_4IVPk", "Złota tekstura"),
    "powieka": ("1633276115947-8d35f394a309", "Camille Brodard", "https://unsplash.com/photos/FTMPYMNw_zQ", "Brew i powieka z bliska"),
    "brew": ("1581003250898-36050e78fcd3", "Le Petit", "https://unsplash.com/photos/Jp4POW00eE0", "Stylizacja brwi"),
    "brew2": ("1698335107935-e2c8287c4947", "Veronika Veronikamaks", "https://unsplash.com/photos/FXdBwvIJWq4", "Wypielęgnowana brew"),
    "usta": ("1643630661247-2474f10e4f70", "Renji Desh", "https://unsplash.com/photos/HpfrqJA1RW8", "Usta w naturalnym odcieniu"),
    "usta2": ("1758605456769-7f3d0939f623", "Klara Kulikova", "https://unsplash.com/photos/L6QQGJmHtsY", "Usta z bliska"),
    "rzesy2": ("1735151226446-1d364b4adc2f", "Victor Sirbu", "https://unsplash.com/photos/kA74I2XMiSQ", "Stylizacja rzęs"),
    "rzesy3": ("1735151225764-eac694642dbf", "Victor Sirbu", "https://unsplash.com/photos/G5JpTUgLDQ4", "Przedłużanie rzęs metodą 1:1"),
    "regulacja": ("1792679430491-328fd662ac0c", "Stefan Vibes", "https://unsplash.com/photos/xG0-x1fBzZo", "Regulacja brwi pęsetą"),
    "oko": ("1548902378-2ec44c906391", "Aleks", "https://unsplash.com/photos/Wude2F3CMss", "Oko i rzęsy z bliska"),
    "makijaz": ("1637851497145-0faa2e456081", "Reece van der Merwe", "https://unsplash.com/photos/4p6XsMzkTsE", "Delikatny makijaż oka"),
    "paznokcie": ("1612887390768-fb02affea7a6", "Jodene Isakowitz", "https://unsplash.com/photos/hvqHtZqNMeI", "Paznokcie w odcieniu różu"),
    "dlonie2": ("1610992015732-2449b76344bc", "Chelson Tamares", "https://unsplash.com/photos/SyCC0GQi5S4", "Wypielęgnowane dłonie"),
    "manicure2": ("1690749138086-7422f71dc159", "Pablo Escobar", "https://unsplash.com/photos/zRkla85Xe2o", "Manicure w trakcie"),
    "pedicure": ("1519415510236-718bdfcd89c8", "Rune Enstad", "https://unsplash.com/photos/qeuJczNo54w", "Pedicure z kwiatami"),
    "kamienie": ("1600334089648-b0d9d3028eb2", "engin akyurt", "https://unsplash.com/photos/ZbzYDboN7fg", "Gorące kamienie na plecach"),
    "kamienie2": ("1656570788546-25ec2aaed5f5", "Doan Anh", "https://unsplash.com/photos/XN5_W-ce7IY", "Kamienie do masażu"),
    "masaz": ("1741522509438-a120c0bb5e88", "Massage a Domicile", "https://unsplash.com/photos/nMVUTY8_gGw", "Masaż relaksacyjny"),
    "plecy": ("1771510581541-58a40280d8c7", "Wilhelm Gunkel", "https://unsplash.com/photos/V2zO8-zYEwU", "Skóra po masażu olejkiem"),
    "reczniki": ("1620733723572-11c53f73a416", "Mediamodifier", "https://unsplash.com/photos/W7AyAs7azHc", "Ręczniki, świeca i dyfuzor"),
    "krople": ("1748543668676-ea8241cb3886", "ibnu ihza", "https://unsplash.com/photos/g6q3lFAe3kA", "Krople serum i liście"),
    "flakon": ("1781344116880-029945a42b75", "Avtar Singh", "https://unsplash.com/photos/MkuwnDkT1s0", "Flakon kosmetyku na podstawce"),
    "zel": ("1748543668687-624e058c367c", "ibnu ihza", "https://unsplash.com/photos/GeG4U-lAF10", "Tekstura żelu"),
    "reczniki2": ("1706795033855-eee02f726868", "Anna Keibalo", "https://unsplash.com/photos/-kYCpF55lIg", "Zwinięte ręczniki"),
    "szlafrok": ("1630595271375-5073a6c0638b", "Usen Parmanov", "https://unsplash.com/photos/I3VF9Cu4agc", "Chwila relaksu w szlafroku"),
    "kwiaty": ("1592765213254-f101ad9b8f76", "Camille Brodard", "https://unsplash.com/photos/vc1fE6QrYlE", "Jasne kwiaty"),
    "spa": ("1762631203805-88841687ab4d", "Ela De Pure", "https://unsplash.com/photos/O_E78mH4J5A", "Jasne wnętrze strefy spa"),
    "gabinet2": ("1630835425197-50feeba99ecd", "Cherosi", "https://unsplash.com/photos/AV0KNliGvQc", "Pokój zabiegowy"),
    "fotel": ("1695527081827-fdbc4e77be9b", "Daniel", "https://unsplash.com/photos/Ui6DZ9A1eXU", "Wnętrze z fotelem i rośliną"),
    "luk": ("1676536162793-faa565d976d4", "Alona Gross", "https://unsplash.com/photos/qtoMPyiIBPA", "Jasne wnętrze z łukiem"),
    "swieca": ("1706795033917-dee116e7cba2", "Anna Keibalo", "https://unsplash.com/photos/q8xEBCO6DQg", "Ręczniki i świeca"),
    "orchidea": ("1621554258209-a4a4305e29e5", "Susan Wilkinson", "https://unsplash.com/photos/8wu28RGKjuE", "Świeca i orchidea"),
    "konsultacja": ("1659989693409-5adc97274bed", "Nate Johnston", "https://unsplash.com/photos/fNSPSQAH1mQ", "Rozmowa z kosmetologiem"),
    "skora": ("1603401712778-ab0575182f12", "xandro Vandewalle", "https://unsplash.com/photos/CxmQXVqzyIE", "Kosmetyk na skórze"),
    "trawy": ("1570451488142-71d08e1511e3", "Patrick Langwallner", "https://unsplash.com/photos/3pR7d-tIRx8", "Suszone trawy"),
    "notes": ("1603188389888-7b80bd0a7e3e", "pure julia", "https://unsplash.com/photos/sx0VVRZpj6s", "Notes z suszonym kwiatem"),
    "podpis": ("1643224781823-5a6ed8e0835c", "Colynary Media", "https://unsplash.com/photos/ZKkuYgbTRl8", "Podpisywanie dokumentu"),
    "pioro": ("1676302440263-c6b4cea29567", "Antony Hyson Seltran", "https://unsplash.com/photos/bsqy5VKBHkc", "Pióro na kartce"),
    "prezent": ("1625552186152-668cd2f0b707", "Olivia Bollen", "https://unsplash.com/photos/ayUGdxRvjV4", "Pudełka prezentowe z suszonymi kwiatami"),
    "prezent2": ("1592903297149-37fb25202dfa", "Mia Golic", "https://unsplash.com/photos/6JtuGvLzh20", "Prezent z kokardą"),
    "wstazka": ("1513885045260-6b3086b24c17", "freestocks", "https://unsplash.com/photos/sM2nqDvg0AM", "Złota wstążka"),
    "kosmetyki2": ("1621468644467-37e6df96e446", "Susan Wilkinson", "https://unsplash.com/photos/GmR4OXwt2p8", "Ręczniki, świeca i szczotka"),
    "notatnik": ("1617177435596-1c9e30d6d608", "Hayley Maxwell", "https://unsplash.com/photos/bdvycycdu-M", "Notatnik i pióro"),
    "susz": ("1700146958186-f7d5b8774c8b", "Sixteen Miles Out", "https://unsplash.com/photos/JqYtgeQCtTk", "Suszone kwiaty"),
    "guasha_dlonie": ("1643379855211-45b5a4ef44c4", "Cherrydeck", "https://unsplash.com/photos/xYSoOJ1Uz2I", "Kamienie gua sha w dłoniach"),
    "guasha": ("1643379855889-850035817d24", "Cherrydeck", "https://unsplash.com/photos/4p77t8fzGFo", "Masaż twarzy kamieniem gua sha"),
    "masaz_twarzy": ("1643684391140-c5056cfd3436", "Dominique Rivas", "https://unsplash.com/photos/rWwuf8yKw4Y", "Masaż twarzy"),
    "masaz_twarzy2": ("1761718209835-c8586b7dcac0", "kimia kazemi", "https://unsplash.com/photos/Xxs9WvkUPLo", "Zabieg na twarz w ciepłym świetle"),
    "trawy_twarz": ("1571816119607-57e48af1caa9", "Andriyko Podilnyk", "https://unsplash.com/photos/JxfYO0hhZGQ", "Twarz i suszone trawy"),
    "brzoskwinia": ("1555820585-c5ae44394b79", "Sunny Ng", "https://unsplash.com/photos/KVIlNRoGwxk", "Pielęgnacja skóry w odcieniach brzoskwini"),
    "zel2": ("1694147185194-f91cd8a50680", "Nazir Ahmad", "https://unsplash.com/photos/A1gPNi60BlI", "Tekstura serum"),
    "rollery": ("1600428877878-1a0fd85beda8", "Viva Luna Studios", "https://unsplash.com/photos/KiQt6CC0BvY", "Roller i serum"),
    "laser2": ("1700760933574-9f0f4ea9aa3b", "Farhad Ibrahimzade", "https://unsplash.com/photos/szpFxaqS658", "Głowica lasera diodowego"),
    "laser3": ("1700760934166-4c766d708139", "Farhad Ibrahimzade", "https://unsplash.com/photos/quaIM4h-u5E", "Zabieg laserem w gabinecie"),
    "nogi_plaza": ("1618842236037-7a612293f34e", "Dmitry Zmiy", "https://unsplash.com/photos/7CtevWD8uEE", "Gładkie nogi w słońcu"),
    "wosk_noga": ("1788014085353-23ecfcc1b670", "Mina Rad", "https://unsplash.com/photos/EM9VdLxwqPs", "Depilacja woskiem"),
    "szpatulki": ("1711562963748-68e34987967a", "Katerina Lunyova", "https://unsplash.com/photos/Z8ooE10lWtQ", "Szpatułki do wosku"),
    "wosk_kapie": ("1696192410531-dc179772a0e8", "Maryam Shittu", "https://unsplash.com/photos/dFAdCxeJmwo", "Ciepły wosk"),
    "nogi3": ("1731128976852-ebb7adf931fa", "Anna Sha", "https://unsplash.com/photos/4LqWQe99mck", "Gładka skóra nóg"),
    "makijaz_aplikacja": ("1709477542170-f11ee7d471a0", "LOLA AZIZADA", "https://unsplash.com/photos/Bv8pYo9RJno", "Precyzyjna aplikacja przy oku"),
    "kreska": ("1595550912256-b24059bb08e8", "Taylor Heery", "https://unsplash.com/photos/7tz7I7naQ8c", "Kreska na powiece"),
    "usta_brokat": ("1580491934306-acf5f6886d90", "Morgan Alley", "https://unsplash.com/photos/deq9ni4EGY8", "Usta z bliska"),
    "balsam": ("1599305090598-fe179d501227", "Brittney Weng", "https://unsplash.com/photos/CSquI0aw_Rg", "Balsam do ust"),
    "usta_kontur": ("1709477542157-9c9249ca2cb6", "LOLA AZIZADA", "https://unsplash.com/photos/wg8HByI517M", "Kontur ust"),
    "brwi_kobieta": ("1592999177797-0f96d5617ed3", "Laura Cukaj", "https://unsplash.com/photos/0KBldNt0zEA", "Naturalne brwi"),
    "rzesy_cieple": ("1639629509821-c54cdd984227", "Milky Way Lashes", "https://unsplash.com/photos/GEct9d7zgos", "Rzęsy w ciepłym świetle"),
    "rzesy_aplikacja": ("1674049406179-d7bf2c263e71", "Bermix Studio", "https://unsplash.com/photos/CqEGy4zAmbI", "Aplikacja rzęs"),
    "brew_oko": ("1586479843395-d1603e97c553", "benti kaur", "https://unsplash.com/photos/K7yNzE6QdxE", "Brew i oko"),
    "rzesy_platki": ("1792679430507-70d169602db1", "Stefan Vibes", "https://unsplash.com/photos/5mau_I4BsQY", "Stylizacja rzęs z płatkami"),
    "rzesy_zlote": ("1715195060250-b321e5cd5171", "Jader Gouveia", "https://unsplash.com/photos/eXpSdovpDeE", "Rzęsy w złotym świetle"),
    "rzesy_makro": ("1709477542149-f4e0e21d590b", "LOLA AZIZADA", "https://unsplash.com/photos/I3y-aJ4DWng", "Rzęsy z bliska"),
    "dlonie_futro": ("1610992015836-7c249d75782d", "Chelson Tamares", "https://unsplash.com/photos/XldjmYB7JpU", "Dłonie z nude manicure"),
    "dlonie3": ("1643648854897-7b5845b4c04c", "Esther Olayiwola", "https://unsplash.com/photos/aFbeH8Qpi2U", "Naturalny manicure"),
    "dlonie4": ("1587729927031-830c32f520da", "allison christine", "https://unsplash.com/photos/vPrqHSLdF28", "Wypielęgnowane paznokcie"),
    "dlon_pierscionek": ("1648844421727-cde6c4246b13", "Yukon Haughton", "https://unsplash.com/photos/vpEQkF0rKtg", "Dłoń z pierścionkiem"),
    "dlon_kubek": ("1667207229735-266c430cca15", "Yosuke Ota", "https://unsplash.com/photos/yiyzz1PedMs", "Dłonie i filiżanka"),
    "stopy_kamienie": ("1577117633143-a2437fb9bdda", "Toranong Mahachai", "https://unsplash.com/photos/xugoOgRPngU", "Kąpiel stóp"),
    "stopy_kwiaty": ("1636333885549-86304699925f", "Jayne Harris", "https://unsplash.com/photos/shlQ0Y190No", "Kąpiel stóp z kwiatami"),
    "stopy_wanna": ("1638859460750-181fcc7936a6", "C WC", "https://unsplash.com/photos/KH4AAPjb-tI", "Stopy po pedicure"),
    "masaz_plecow": ("1639162906614-0603b0ae95fd", "Simon HUMLER", "https://unsplash.com/photos/-AakIaAPV0w", "Masaż pleców"),
    "kamienie3": ("1696841212541-449ca29397cc", "Taylor Heery", "https://unsplash.com/photos/_TyrA1RUaiI", "Masaż gorącymi kamieniami"),
    "olejek_plecy": ("1544161515-4ab6ce6db874", "alan caishan", "https://unsplash.com/photos/cU53ZFBr3lk", "Olejek do masażu"),
    "masaz2": ("1741522509407-41cfe73b0b75", "Massage a Domicile", "https://unsplash.com/photos/3aGV2ViCzrM", "Masaż relaksacyjny"),
    "masaz_ramion": ("1649751295468-953038600bef", "yury kirillov", "https://unsplash.com/photos/Y1JKxNFwZx4", "Masaż ramion"),
    "olejek": ("1662467191303-d1010dfbb89c", "olga volkovitskaia", "https://unsplash.com/photos/1AlX8wezPpM", "Flakon olejku"),
    "ramie": ("1654864471383-50ac3ed9b4f6", "Wilhelm Gunkel", "https://unsplash.com/photos/R1W2WW3AXh4", "Skóra po masażu"),
    "olejek_skora": ("1723109438209-2f6402e08c7c", "Mukul Kumar", "https://unsplash.com/photos/oWfo8H7wvWo", "Olejek na skórze"),
    "sloik_dlonie": ("1667803597410-f7876c2536c9", "Dear Scrub", "https://unsplash.com/photos/632S0y68B6s", "Słoiczek kosmetyku w dłoniach"),
    "sloik_len": ("1667803546829-abb1c481ea76", "Dear Scrub", "https://unsplash.com/photos/m-_GR1pjekg", "Kosmetyk na lnianej pościeli"),
    "susz_dlonie": ("1765691622563-a57c825c8223", "Alina Chernovolova", "https://unsplash.com/photos/TESRMXNkYiI", "Suszone kwiaty w dłoniach"),
    "olejek_pomarancza": ("1655717669637-e8d3a4f7ed97", "Andrzej Gdula", "https://unsplash.com/photos/-k6tp_5AyuM", "Olejek, pomarańcza i trawy"),
    "swiece2": ("1636714507452-48716cfa1818", "Mary Skrynnikova", "https://unsplash.com/photos/8QNjTDIlf-g", "Świece i dyfuzor"),
    "pokoj": ("1611920630418-f587fdc3bf94", "visualsofdana", "https://unsplash.com/photos/IfsRTQu6Djk", "Pokój zabiegowy"),
    "lozko": ("1611920629515-3f76f8c36b37", "visualsofdana", "https://unsplash.com/photos/GCIgPlc0SLU", "Łóżko zabiegowe"),
    "spa_swiatla": ("1761470575018-135c213340eb", "Dominik Neuner", "https://unsplash.com/photos/9qYFu1NzpS8", "Strefa relaksu"),
    "jedwab": ("1714636608872-048fc9231892", "Pawel Czerwinski", "https://unsplash.com/photos/q-3pnV8MKWE", "Jedwabista faktura"),
    "salonik": ("1611920630905-426e08849c32", "visualsofdana", "https://unsplash.com/photos/yh-fbjGNrPU", "Poczekalnia gabinetu"),
}

# Zdjęcia podstron: pierwsze — nagłówek, dwa kolejne — kolaż we wstępie, ostatnie — tło wezwania do rozmowy,
# pozostałe — kadry między sekcjami.
GALERIE = {
    "zabiegi-na-twarz": ["twarz_relaks", "maska", "serum", "guasha", "twarz_zabieg", "masaz_twarzy", "krem", "trawy_twarz", "twarz",
                         "masaz_twarzy2", "krople", "rollery", "brzoskwinia", "guasha_dlonie", "zel", "zel2", "pipeta"],
    "depilacja": ["laser", "nogi", "wosk", "laser2", "nogi2", "wosk_noga", "laser3", "szpatulki", "nogi_plaza", "wosk2", "nogi3",
                  "depilacja", "wosk_kapie"],
    "makijaz-permanentny": ["powieka", "brew", "usta", "makijaz_aplikacja", "brwi_kobieta", "usta_kontur", "kreska", "brew2", "usta2",
                            "balsam", "brwi", "usta_brokat", "susz"],
    "brwi-i-rzesy": ["rzesy", "regulacja", "oko", "rzesy_aplikacja", "brew_oko", "rzesy_platki", "makijaz", "rzesy_cieple", "rzesy3",
                     "rzesy_makro", "rzesy2", "rzesy_zlote"],
    "dlonie-i-stopy": ["paznokcie", "manicure2", "dlonie2", "dlonie_futro", "dlonie3", "manicure", "dlonie4", "stopy_kwiaty", "pedicure",
                       "stopy_wanna", "dlon_pierscionek", "dlonie", "stopy_kamienie", "dlon_kubek"],
    "zabiegi-na-cialo": ["kamienie", "masaz", "kamienie2", "masaz_plecow", "olejek_plecy", "kamienie3", "masaz2", "plecy", "masaz_ramion",
                         "olejek_skora", "ramie", "reczniki", "olejek", "cialo"],
    "cennik": ["kosmetyki", "krople", "flakon", "zel", "serum", "krem", "olejek", "balsam", "sloik_len", "pipeta", "rollery", "kosmetyki2",
               "olejek_pomarancza"],
    "faq": ["reczniki2", "szlafrok", "kwiaty", "wnetrze", "spa_swiatla", "swieca"],
    "o-gabinecie": ["spa", "gabinet2", "fotel", "luk", "pokoj", "lozko", "salonik", "salon", "orchidea", "swiece2", "szlafrok",
                    "spa_swiatla", "swieca"],
    "przeciwwskazania": ["konsultacja", "skora", "pipeta", "sloik_dlonie", "kwiaty", "krem", "jedwab", "trawy", "susz_dlonie", "susz"],
    "karta-klienta": ["notes", "podpis", "pioro", "susz", "susz_dlonie", "jedwab", "trawy"],
    "bony-i-karnety": ["prezent", "prezent2", "wstazka", "kosmetyki2", "swiece2", "sloik_len", "kwiaty"],
    "regulamin": ["notatnik", "pioro", "susz", "trawy", "jedwab", "kwiaty", "orchidea", "susz_dlonie", "reczniki2"],
}


def img(klucz: str, szer: int = 1200, klasa: str = "", ladowanie: str = "lazy") -> str:
    zid, autor, _, alt = ZDJECIA[klucz]
    baza = f"https://images.unsplash.com/photo-{zid}?auto=format&fit=crop&q=70"
    srcset = ", ".join(f"{baza}&w={w} {w}w" for w in (480, 800, 1200, 1800) if w <= szer * 1.5)
    return (f'<img class="{klasa}" src="{baza}&w={szer}" srcset="{srcset}" sizes="(max-width: 800px) 100vw, {szer}px" '
            f'alt="{html.escape(alt)}" loading="{ladowanie}" decoding="async">')


# --- dokumenty → podstrony ----------------------------------------------------------------------------
DOKUMENTY = {
    "zabiegi_twarz.md": ("zabiegi-na-twarz", "Zabiegi na twarz", "twarz", "oferta"),
    "depilacja.md": ("depilacja", "Depilacja laserowa i woskiem", "depilacja", "oferta"),
    "makijaz_permanentny.md": ("makijaz-permanentny", "Makijaż permanentny", "brwi", "oferta"),
    "brwi_i_rzesy.md": ("brwi-i-rzesy", "Brwi i rzęsy", "rzesy", "oferta"),
    "dlonie_i_stopy.md": ("dlonie-i-stopy", "Dłonie i stopy", "manicure", "oferta"),
    "zabiegi_na_cialo.md": ("zabiegi-na-cialo", "Zabiegi na ciało", "cialo", "oferta"),
    "cennik.md": ("cennik", "Cennik", "kosmetyki", "info"),
    "faq.md": ("faq", "Najczęstsze pytania", "wnetrze", "info"),
    "o_salonie.md": ("o-gabinecie", "O gabinecie", "salon", "info"),
    "przeciwwskazania_ogolne.md": ("przeciwwskazania", "Przeciwwskazania i bezpieczeństwo", None, "info"),
    "karta_klienta.md": ("karta-klienta", "Karta klienta", None, "info"),
    "bony_i_karnety.md": ("bony-i-karnety", "Bony i karnety", "bony", "info"),
    "regulamin.md": ("regulamin", "Regulamin", None, "info"),
}
OFERTA = [  # kategorie na stronie głównej: (plik, krótki opis, cena „od”)
    ("zabiegi_twarz.md", "Oczyszczanie wodorowe, peelingi kwasami, mezoterapia mikroigłowa, radiofrekwencja, masaż Kobido.", "od 130 zł"),
    ("depilacja.md", "Laser diodowy 808 nm z chłodzoną głowicą oraz depilacja woskiem — także jasnych włosów.", "od 30 zł"),
    ("makijaz_permanentny.md", "Brwi pudrowe, usta, kreska i zagęszczenie linii rzęs — dopigmentowanie w cenie.", "od 700 zł"),
    ("brwi_i_rzesy.md", "Henna, laminacja brwi, lifting rzęs, przedłużanie metodą 1:1 i objętościową.", "od 40 zł"),
    ("dlonie_i_stopy.md", "Manicure klasyczny, hybrydowy i żelowy, pedicure, zabiegi parafinowe.", "od 80 zł"),
    ("zabiegi_na_cialo.md", "Masaż relaksacyjny i gorącymi kamieniami, drenaż limfatyczny, presoterapia.", "od 100 zł"),
]
WSTEPY = {
    "cennik.md": "Ceny brutto w złotych. Konsultacja jest odliczana od ceny zabiegu wykonanego w ciągu 30 dni.",
    "faq.md": "Odpowiedzi na pytania, które klientki i klienci zadają nam najczęściej.",
    "regulamin.md": "Zasady rezerwacji, zadatków, odwoływania wizyt, płatności i reklamacji.",
    "przeciwwskazania_ogolne.md": "Ogólne zasady bezpieczeństwa. Szczegółowe przeciwwskazania znajdziesz przy każdym zabiegu.",
    "karta_klienta.md": "Jak działa wywiad przed zabiegiem i karta, którą możesz przygotować z Lumi przed wizytą.",
}


LICZBY = re.compile(r"(?<![\w>])(?:(?:od|do|ok\.|max\.|min\.) )?\d+(?:[,.]\d+)?(?:[–-]\d+(?:[,.]\d+)?)?\s?"
                    r"(?:zł|%|minut\w*|min\b|godzin\w*|godz\.|dni|dnia|doby|tygodni\w*|miesi\w+|lat|lata|zabieg\w*|nm|°C)(?!\w)")


def inline(t: str, wyroznij: bool = False) -> str:
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    return LICZBY.sub(r'<span class="wyroznik">\g<0></span>', t) if wyroznij else t


def md_html(tresc: str, cennik: bool = False, wyroznij: bool = False) -> str:
    """Prosty renderer Markdown dla dokumentów bazy wiedzy: akapity, listy (- / 1.) z jednym poziomem zagnieżdżenia."""
    out, akapit, lista, typ = [], [], [], None

    def zamknij_akapit():
        if akapit:
            out.append(f"<p>{inline(' '.join(akapit), wyroznij)}</p>")
            akapit.clear()

    def zamknij_liste():
        nonlocal typ
        if lista:
            elementy = []
            for tekst, pod in lista:
                podlista = "<ul>" + "".join(f"<li>{inline(x, wyroznij)}</li>" for x in pod) + "</ul>" if pod else ""
                m = re.match(r"^(.+?) — (.+)$", tekst) if cennik else None
                if m:
                    # „Zabieg — 220 zł, czas ok. 60 minut.” → cena w kolumnie, reszta jako opis pod nazwą
                    cena, _, reszta = m[2].rstrip(".").partition(", ")
                    opis = f'<span class="opis">{inline(reszta[:1].upper() + reszta[1:])}</span>' if reszta else ""
                    elementy.append(f'<li class="pozycja"><span class="nazwa">{inline(m[1])}{opis}</span>'
                                    f'<span class="kropki"></span><span class="cena">{inline(cena)}</span>{podlista}</li>')
                else:
                    elementy.append(f"<li>{inline(tekst, wyroznij)}{podlista}</li>")
            klasa = ' class="cennik-lista"' if cennik and typ == "ul" else ""
            out.append(f"<{typ}{klasa}>{''.join(elementy)}</{typ}>")
            lista.clear()
            typ = None

    for linia in tresc.splitlines():
        if not linia.strip():
            zamknij_akapit()
            continue
        m_pod = re.match(r"^\s{2,}[-*] (.+)$", linia)
        m_ul = re.match(r"^[-*] (.+)$", linia)
        m_ol = re.match(r"^\d+\. (.+)$", linia)
        if m_pod and lista:
            lista[-1][1].append(m_pod[1])
        elif m_ul or m_ol:
            zamknij_akapit()
            nowy = "ul" if m_ul else "ol"
            if typ and typ != nowy:
                zamknij_liste()
            typ = nowy
            lista.append(((m_ul or m_ol)[1], []))
        else:
            zamknij_liste()
            akapit.append(linia.strip())
    zamknij_akapit()
    zamknij_liste()
    return "\n".join(out)


def bloki_dokumentu(tekst: str, plik: str):
    """Dzieli dokument dokładnie jak indeksuj.sekcje() + podziel_dlugie(); zwraca tytuł i listę bloków."""
    tytul, h2, h3, bufor, bloki, nr = "", "", "", [], [], 0

    def zamknij():
        nonlocal nr
        tresc = "\n".join(bufor).strip()
        bufor.clear()
        if not tresc:
            return
        sciezka = f"{h2} > {h3}" if h3 else (h2 or tytul)
        czesci = podziel_dlugie(tresc)
        ids = []
        for i, _ in enumerate(czesci, 1):
            nr += 1
            ids.append((f"{plik}#{nr}", sciezka + (f" (cz. {i})" if len(czesci) > 1 else ""), nr))
        bloki.append({"typ": "fragment", "h3": h3, "h2": h2, "tresc": tresc, "ids": ids})

    for linia in tekst.splitlines():
        if linia.startswith("# "):
            zamknij(); tytul = linia[2:].strip()
        elif linia.startswith("## "):
            zamknij(); h2, h3 = linia[3:].strip(), ""
            bloki.append({"typ": "h2", "tekst": h2})
        elif linia.startswith("### "):
            zamknij(); h3 = linia[4:].strip()
        else:
            bufor.append(linia)
    zamknij()
    return tytul, bloki


def slug_sekcji(t: str) -> str:
    t = t.lower()
    for a, b in zip("ąćęłńóśźż", "acelnoszz"):
        t = t.replace(a, b)
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:60]


# --- Lumi: awatar (perła z zamkniętymi oczami i rzęsami — spokój gabinetu + nawiązanie do stylizacji rzęs) ------
def lumi_svg(klasa: str = "lumi") -> str:
    return f"""<svg class="{klasa}" viewBox="0 0 64 64" aria-hidden="true" focusable="false">
      <defs>
        <radialGradient id="lumiPerla" cx="36%" cy="28%" r="80%"><stop offset="0" stop-color="#fffaf5"/><stop offset=".4" stop-color="#f6e0d4"/><stop offset=".78" stop-color="#dfae9b"/><stop offset="1" stop-color="#b47c68"/></radialGradient>
        <linearGradient id="lumiZloto" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#f6e4c6"/><stop offset="1" stop-color="#b9946c"/></linearGradient>
        <linearGradient id="lumiPoblask" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#fff" stop-opacity=".9"/><stop offset=".45" stop-color="#f1d6e4" stop-opacity=".1"/><stop offset=".8" stop-color="#d8c4f0" stop-opacity=".5"/><stop offset="1" stop-color="#f6e4c6" stop-opacity=".9"/></linearGradient>
        <radialGradient id="lumiRumieniec"><stop offset="0" stop-color="#e3907f" stop-opacity=".5"/><stop offset="1" stop-color="#e3907f" stop-opacity="0"/></radialGradient>
      </defs>
      <circle class="lumi-aura" cx="32" cy="32" r="30.5" fill="none" stroke="url(#lumiZloto)" stroke-width="1.3" stroke-dasharray=".1 4.6" stroke-linecap="round"/>
      <g class="lumi-glowa">
        <circle cx="32" cy="33" r="24" fill="url(#lumiPerla)"/>
        <circle cx="32" cy="33" r="23.4" fill="none" stroke="url(#lumiPoblask)" stroke-width="1.2" opacity=".8"/>
        <ellipse cx="23.5" cy="21.5" rx="7.5" ry="3.4" fill="#fff" opacity=".6" transform="rotate(-30 23.5 21.5)"/>
        <ellipse cx="43" cy="47" rx="5" ry="1.6" fill="#fff" opacity=".22" transform="rotate(-38 43 47)"/>
        <g class="lumi-oczy" fill="none" stroke="#5a3f33" stroke-linecap="round">
          <path d="M21.4 35.4q3.6 3.6 7.2 0M35.4 35.4q3.6 3.6 7.2 0" stroke-width="1.45"/>
          <path d="M23 36.9l-.9 1.5M25 37.4v1.8M27 36.9l.9 1.5M37 36.9l-.9 1.5M39 37.4v1.8M41 36.9l.9 1.5" stroke-width=".95"/>
        </g>
        <ellipse cx="20" cy="41.6" rx="3.4" ry="1.8" fill="url(#lumiRumieniec)"/>
        <ellipse cx="44" cy="41.6" rx="3.4" ry="1.8" fill="url(#lumiRumieniec)"/>
        <path d="M30.2 43.6q1.8 1.4 3.6 0" fill="none" stroke="#5a3f33" stroke-width="1.15" stroke-linecap="round"/>
      </g>
      <path class="lumi-iskra" d="M52 3.5l1.5 4.3 4.3 1.5-4.3 1.5L52 15.1l-1.5-4.3-4.3-1.5 4.3-1.5z" fill="url(#lumiZloto)"/>
    </svg>"""


# --- wspólny układ strony --------------------------------------------------------------------------------
def nawigacja(aktywny: str = "") -> str:
    oferta = "".join(f'<a href="/{DOKUMENTY[p][0]}"{" aria-current=page" if DOKUMENTY[p][0] == aktywny else ""}>'
                     f'<span class="rozwijane-miniatura">{img(GALERIE[DOKUMENTY[p][0]][0], 160)}</span>{DOKUMENTY[p][1]}</a>'
                     for p, _, _ in OFERTA)
    linki = [("cennik", "Cennik"), ("faq", "FAQ"), ("o-gabinecie", "O gabinecie")]
    return f"""
  <div class="postep-strony" aria-hidden="true"><i></i></div>
  <div class="demo-pasek" role="note">Strona demonstracyjna projektu studenckiego — <strong>gabinet Lumenia jest fikcyjny</strong>, dane kontaktowe są przykładowe.</div>
  <header class="naglowek" id="naglowek">
    <a class="logo" href="/">Lumenia<span>gabinet kosmetologii</span></a>
    <button class="menu-przycisk" aria-label="Menu" aria-expanded="false" data-menu><i></i><i></i></button>
    <nav aria-label="Menu główne" id="menu">
      <div class="rozwijane"><button type="button" aria-haspopup="true">Oferta <span aria-hidden="true">▾</span></button><div class="rozwijane-panel">{oferta}</div></div>
      {"".join(f'<a href="/{s}"{" aria-current=page" if s == aktywny else ""}>{t}</a>' for s, t in linki)}
      <a href="/#kontakt">Kontakt</a>
      <button class="przycisk przycisk-maly" data-otworz-czat>Zapytaj Lumi</button>
    </nav>
  </header>"""


def stopka() -> str:
    dokumenty = "".join(f'<li><a href="/{s}">{t}</a></li>' for _, (s, t, _, _) in DOKUMENTY.items())
    autorzy = {}
    for _, a, u, _ in ZDJECIA.values():
        autorzy.setdefault(a, u)
    lista_autorow = ", ".join(f'<a href="{u}" rel="noopener" target="_blank">{a}</a>' for a, u in autorzy.items())
    return f"""
  <footer class="stopka">
    <div class="stopka-wielki ujawnij" aria-hidden="true">Lumenia</div>
    <div class="stopka-siatka">
      <div><a class="logo logo-jasne" href="/">Lumenia<span>gabinet kosmetologii</span></a>
        <p>ul. Słoneczna 14, 00-000 Przykładowo<br>tel. +48 000 000 000 · kontakt@lumenia.example</p>
        <p>pon.–pt. 9:00–20:00 · sob. 9:00–15:00</p></div>
      <div><h3>Dokumentacja gabinetu</h3><ul class="stopka-linki">{dokumenty}</ul></div>
      <div><h3>O projekcie</h3><p>Lumenia jest gabinetem fikcyjnym. Strona i asystentka Lumi powstały jako projekt studencki „Asystent AI z RAG na własnej dokumentacji”. Lumi odpowiada wyłącznie na podstawie dokumentów z tej strony, nie udziela porad medycznych i może się mylić. Treść rozmów nie jest zapisywana.</p>
        <p class="drobne">Model: Qwen (Cloudflare Workers AI) · embeddingi: bge-m3.</p>
        <details class="drobne autorzy"><summary>Zdjęcia: Unsplash (licencja Unsplash) — autorzy</summary><p>{lista_autorow}.</p></details></div>
    </div>
  </footer>"""


WIDGET = f"""
  <button class="czat-przycisk" data-otworz-czat aria-label="Otwórz czat z asystentką Lumi">
    <span class="czat-przycisk-awatar">{lumi_svg()}</span>
    <span class="czat-przycisk-tekst">Zapytaj Lumi</span>
  </button>
  <section class="czat" id="czat" aria-label="Czat z asystentką Lumi" hidden>
    <header class="czat-naglowek">
      <div class="czat-awatar" aria-hidden="true">{lumi_svg()}<i></i></div>
      <div class="czat-tytul"><strong>Lumi</strong><small>asystentka gabinetu · odpowiada na podstawie dokumentacji</small></div>
      <button class="czat-ikona" data-nowa-rozmowa aria-label="Nowa rozmowa" title="Nowa rozmowa">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 5V2L7 6l5 4V7a5 5 0 1 1-5 5H5a7 7 0 1 0 7-7z"/></svg></button>
      <button class="czat-ikona" data-pelny-ekran aria-label="Pełny ekran" title="Pełny ekran">
        <svg class="ikona-pelny" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 4h6v2H6v4H4zm10 0h6v6h-2V6h-4zM4 14h2v4h4v2H4zm14 0h2v6h-6v-2h4z"/></svg>
        <svg class="ikona-zwin" viewBox="0 0 24 24" aria-hidden="true"><path d="M8 4h2v6H4V8h4zm6 0h2v4h4v2h-6zM4 14h6v6H8v-4H4zm10 0h6v2h-4v4h-2z"/></svg></button>
      <button class="czat-ikona" data-zamknij-czat aria-label="Zamknij czat" title="Zamknij">
        <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6.4 5 12 10.6 17.6 5 19 6.4 13.4 12l5.6 5.6-1.4 1.4-5.6-5.6L6.4 19 5 17.6 10.6 12 5 6.4z"/></svg></button>
    </header>
    <div class="czat-wiadomosci" id="wiadomosci" aria-live="polite"></div>
    <form class="czat-formularz" id="formularz">
      <input id="pole" name="wiadomosc" autocomplete="off" maxlength="600" placeholder="Zapytaj o zabieg, cenę, przeciwwskazania…" aria-label="Twoja wiadomość">
      <button class="przycisk" type="submit" aria-label="Wyślij"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M3 20.5 21 12 3 3.5v6.6L15 12 3 13.9z"/></svg></button>
    </form>
    <p class="czat-stopka">Lumi może się mylić. Nie stawia diagnoz — o kwalifikacji do zabiegu decyduje kosmetolog.</p>
  </section>"""

KURTYNA = """
  <div class="kurtyna" aria-hidden="true"><div class="kurtyna-logo"><span>L</span><span>u</span><span>m</span><span>e</span><span>n</span><span>i</span><span>a</span></div>
    <div class="kurtyna-linia"><i></i></div><p>gabinet kosmetologii</p></div>"""


def strona(tytul: str, tresc: str, aktywny: str = "", opis: str = "") -> str:
    return f"""<!DOCTYPE html>
<html lang="pl">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(tytul)} — Lumenia (gabinet fikcyjny)</title>
  <meta name="description" content="{html.escape(opis or 'Fikcyjny gabinet kosmetologii Lumenia z asystentką AI Lumi — projekt studencki RAG.')}">
  <meta name="theme-color" content="#2c201a">
  <link rel="icon" href="/lumi.svg" type="image/svg+xml">
  <script>try{{if(!sessionStorage.getItem("lumenia-intro")&&!matchMedia("(prefers-reduced-motion: reduce)").matches){{document.documentElement.classList.add("intro");sessionStorage.setItem("lumenia-intro","1")}}}}catch(e){{}}document.documentElement.classList.add("js")</script>
  <link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link rel="preconnect" href="https://images.unsplash.com">
  <link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:ital,wght@0,400;0,500;0,600;1,400;1,500&family=Manrope:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="/style.css">
</head>
<body>{KURTYNA}{nawigacja(aktywny)}
  <main id="tresc">{tresc}</main>{stopka()}{WIDGET}
  <div class="kursor" aria-hidden="true"><span>Zobacz</span></div>
  <script src="/karta.js" defer></script>
  <script src="/app.js" defer></script>
  <script src="/strona.js" defer></script>
</body>
</html>
"""


def kadr(klucz: str, klasa: str = "", szer: int = 1400, paralaksa: bool = True) -> str:
    """Zdjęcie z animacją odsłonięcia (i opcjonalną paralaksą) — używane w kolażach i między sekcjami."""
    p = ' data-paralaksa="0.08"' if paralaksa else ""
    return f'<div class="odslona {klasa}"><div class="odslona-wnetrze"{p}>{img(klucz, szer)}</div></div>'


# Etykiety przy sekcjach zabiegów — wartości przepisane wprost z cennika (cennik.md), dopasowane ręcznie.
CHIPY = {
    "Oczyszczanie wodorowe twarzy": ["220 zł", "ok. 60 min"],
    "Oczyszczanie manualne z peelingiem kawitacyjnym": ["200 zł", "ok. 75 min"],
    "Peeling kawitacyjny": ["130 zł", "ok. 40 min"],
    "Mikrodermabrazja diamentowa": ["180 zł", "ok. 50 min"],
    "Peeling kwasem migdałowym 40%": ["190 zł", "ok. 45 min"],
    "Peeling kwasem pirogronowym 50%": ["230 zł", "ok. 45 min"],
    "Mezoterapia mikroigłowa (dermapen)": ["od 350 zł", "ok. 75 min"],
    "Mezoterapia bezigłowa z kwasem hialuronowym": ["250 zł", "ok. 60 min"],
    "Radiofrekwencja twarzy (RF)": ["260 zł", "ok. 60 min"],
    "Japoński masaż twarzy Kobido": ["220 zł", "ok. 60 min"],
    "Zabieg nawilżający z ampułką i maską algową": ["170 zł", "ok. 50 min"],
    "Depilacja laserowa — jak działa": ["od 120 zł", "za obszar"],
    "Depilacja woskiem": ["od 30 zł"],
    "Czym jest makijaż permanentny": ["od 700 zł"],
    "Konsultacja i rysunek wstępny": ["100 zł", "ok. 45 min"],
    "Dopigmentowanie": ["w cenie zabiegu"],
    "Regulacja i henna brwi": ["od 40 zł"],
    "Laminacja brwi": ["160 zł"],
    "Lifting rzęs": ["170 zł"],
    "Przedłużanie rzęs": ["od 230 zł", "ok. 2–2,5 godz."],
    "Manicure klasyczny": ["80 zł"],
    "Manicure hybrydowy": ["od 120 zł"],
    "Manicure żelowy": ["200 zł"],
    "Pedicure klasyczny": ["140 zł"],
    "Pedicure hybrydowy": ["170 zł"],
    "Parafina na dłonie i stopy": ["od 40 zł"],
    "Masaż relaksacyjny": ["od 120 zł"],
    "Masaż gorącymi kamieniami": ["260 zł", "75 min"],
    "Drenaż limfatyczny manualny": ["220 zł", "60 min"],
    "Presoterapia": ["100 zł", "45 min"],
    "Peeling całego ciała z masażem nawilżającym": ["190 zł", "60 min"],
}
# Hasła na pasach zdjęć między sekcjami (tekst dekoracyjny strony, nie wiedza Lumi).
HASLA = {
    "zabiegi-na-twarz": ["Skóra, która odzyskuje blask", "Czas tylko dla twarzy", "Lekkość i świeżość"],
    "depilacja": ["Gładkość bez pośpiechu", "Komfort w każdym sezonie"],
    "makijaz-permanentny": ["Rysunek, który budzi się z Tobą", "Precyzja w każdej linii"],
    "brwi-i-rzesy": ["Spojrzenie w najlepszej formie"],
    "dlonie-i-stopy": ["Detale widać w każdym geście", "Lekkość od stóp"],
    "zabiegi-na-cialo": ["Ciepło, oddech, regeneracja"],
    "cennik": ["Przejrzyście, bez niespodzianek", "Każda pozycja ze źródłem"],
    "faq": ["Pytaj śmiało"],
    "o-gabinecie": ["Miejsce, w którym zwalnia czas", "Higiena i spokój"],
    "przeciwwskazania": ["Bezpieczeństwo przed efektem", "Najpierw rozmowa"],
    "karta-klienta": ["Rozmowa, zanim zaczniemy"],
    "bony-i-karnety": ["Prezent, który się czuje"],
    "regulamin": ["Jasne zasady, spokojna wizyta", "Bez drobnego druku"],
}
TYPY = [("rzeciwwskazani", "uwaga", "Ważne przed zabiegiem"), ("Alergi", "uwaga", "Ważne"),
        ("Zalecenia", "zalecenia", "Po zabiegu"), ("Gojenie", "zalecenia", "Po zabiegu"),
        ("Przygotowanie", "przygotowanie", "Przed zabiegiem"), ("Działania niepożądane", "uwaga", "Ważne")]
IKONY = {
    "uwaga": '<svg viewBox="0 0 24 24"><path d="M12 3 2.5 20h19zm0 5v6m0 2.6v.1" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "zalecenia": '<svg viewBox="0 0 24 24"><path d="M12 21c5 0 9-4 9-9s-4-9-9-9-9 4-9 9 4 9 9 9zm-4-9 3 3 5-6" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "przygotowanie": '<svg viewBox="0 0 24 24"><path d="M12 7v5l3 2m6-2a9 9 0 1 1-18 0 9 9 0 0 1 18 0z" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
}


def typ_fragmentu(*naglowki: str):
    for n in naglowki:
        for wzor, typ, etykieta in TYPY:
            if n and wzor in n:
                return typ, etykieta
    return None, None


def pas(klucz: str, haslo: str, kierunek: int) -> str:
    """Pas zdjęcia na całą szerokość: okno otwiera się przy przewijaniu, hasło przesuwa się w poziomie."""
    return (f'<div class="dok-pas" aria-hidden="true"><div class="dok-pas-tlo"><div data-paralaksa="0.22">{img(klucz, 1800)}</div></div>'
            f'<p class="dok-pas-tekst" data-przesuw="{0.35 * kierunek}"><span>{html.escape(haslo)}</span><i>✦</i><span>{html.escape(haslo)}</span></p></div>')


def podstrona(plik: str, tekst: str, url_fragmentu: dict) -> str:
    slug, tytul, _, rodzaj = DOKUMENTY[plik]
    galeria = GALERIE[slug]
    _, bloki = bloki_dokumentu(tekst, plik)
    faq = plik == "faq.md"
    regulamin = plik == "regulamin.md"
    cennik = plik == "cennik.md"
    pula = galeria[3:-1] or galeria[1:]
    sekcje_h2 = [b["tekst"] for b in bloki if b["typ"] == "h2"]
    ile = len(sekcje_h2)
    hasla = HASLA.get(slug, [tytul])

    # --- treść sekcji: fragmenty z typami (przeciwwskazania, zalecenia, przygotowanie) ---
    sekcje = []  # (h2, [html fragmentów])
    for b in bloki:
        if b["typ"] == "h2":
            sekcje.append((b["tekst"], []))
            continue
        glowny_id, _, nr = b["ids"][0]
        dodatkowe = "".join(f'<span class="kotwica" id="f{n}"></span>' for _, _, n in b["ids"][1:])
        tresc_html = md_html(b["tresc"], cennik=cennik, wyroznij=not cennik)
        zrodlo = f'<span class="fragment-id" title="Identyfikator fragmentu w bazie wiedzy Lumi">{glowny_id}</span>'
        if faq:
            sekcje[-1][1].append(f'<details class="fragment faq-pytanie" id="f{nr}"><summary>{inline(b["h2"])}</summary>'
                                 f'<div class="faq-odpowiedz">{tresc_html}{zrodlo}</div></details>{dodatkowe}')
        else:
            typ, etykieta = typ_fragmentu(b["h3"], b["h2"])
            klasa = f" fragment-{typ}" if typ else ""
            if b["h3"]:
                ikona = f'<span class="fragment-ikona" aria-hidden="true">{IKONY[typ]}</span>' if typ else ""
                naglowek = f"<h3>{ikona}{inline(b['h3'])}</h3>"
            elif typ:
                naglowek = f'<p class="fragment-etykieta"><span class="fragment-ikona" aria-hidden="true">{IKONY[typ]}</span>{etykieta}</p>'
            else:
                naglowek = ""
            sekcje[-1][1].append(f'<div class="fragment{klasa}" id="f{nr}">{naglowek}{tresc_html}{zrodlo}</div>{dodatkowe}')
        for fid, _, n in b["ids"]:
            url_fragmentu[fid] = f"/{slug}#f{n}"

    # --- układ sekcji ---
    czesci, pigulki, nr_pasa, uzyte = [], [], 0, 0
    if faq:
        pytania = "".join(f'<section class="dok-sekcja-faq" id="s-{slug_sekcji(h2)}">{"".join(fr)}</section>' for h2, fr in sekcje)
        czesci.append(f"""
      <div class="faq-uklad">
        <header class="dok-sekcja-bok">
          <span class="dok-nr-duzy" aria-hidden="true">?</span>
          <h2 class="dziel">Pytania, które <em>słyszymy najczęściej</em></h2>
          <ul class="dok-chipy"><li>{ile} pytań</li><li class="chip-typ">odpowiedzi ze źródłem</li></ul>
          {kadr(pula[0], "luk", 700)}
        </header>
        <div class="faq-lista dok-faq">{pytania}</div>
      </div>""")
    else:
        for i, (h2, fragmenty) in enumerate(sekcje):
            kotwica = "s-" + slug_sekcji(h2)
            if regulamin and h2.startswith("§"):
                numer, _, tytul_h2 = h2.partition(". ")
            else:
                numer, tytul_h2 = f"{i + 1:02d}", h2
            pigulki.append(f'<a href="#{kotwica}"><small>{numer}</small>{inline(tytul_h2)}</a>')
            chipy = [f'<li class="chip-cena">{CHIPY[h2][0]}</li>'] + [f"<li>{c}</li>" for c in CHIPY[h2][1:]] if h2 in CHIPY else []
            typ, etykieta = typ_fragmentu(h2)
            if typ:
                chipy.append(f'<li class="chip-typ">{etykieta}</li>')
            n_fr = sum(f.count('class="fragment') for f in fragmenty)
            chipy.append(f'<li class="chip-zrodlo">{n_fr} {"fragment" if n_fr == 1 else "fragmenty" if 2 <= n_fr <= 4 else "fragmentów"} w bazie Lumi</li>')
            zdjecie = ""
            if len(pula) >= ile or i % 2 == 0:
                zdjecie = kadr(pula[uzyte % len(pula)], "luk", 700)
                uzyte += 1
            czesci.append(f"""
      <section class="dok-sekcja" id="{kotwica}">
        <header class="dok-sekcja-bok">
          <span class="dok-nr-duzy" aria-hidden="true">{numer}</span>
          <h2 class="dziel">{inline(tytul_h2)}</h2>
          <ul class="dok-chipy">{''.join(chipy)}</ul>
          {zdjecie}
        </header>
        <div class="dok-sekcja-tresc">{''.join(fragmenty)}</div>
      </section>""")
            if i % 3 == 2 and i < ile - 1:  # pas zdjęcia co trzy sekcje
                czesci.append(pas(pula[(uzyte + 3) % len(pula)] if len(pula) > 3 else galeria[0], hasla[nr_pasa % len(hasla)], -1 if nr_pasa % 2 else 1))
                nr_pasa += 1

    wstep = WSTEPY.get(plik) or next((o for p, o, _ in OFERTA if p == plik), "")
    cena = next((c for p, _, c in OFERTA if p == plik), None)
    fragmentow = sum(len(b["ids"]) for b in bloki if b["typ"] == "fragment")
    slowa = len(tekst.split())
    fakty = [(int(re.sub(r"\D", "", cena)), " zł", "cena od")] if cena else []
    fakty += [(ile, "", "pytań w FAQ" if faq else "sekcji w dokumencie"), (fragmentow, "", "fragmentów w bazie Lumi"),
              (max(1, round(slowa / 200)), " min", "czytania")]
    fakty_html = "".join(f'<li><strong data-licznik="{w}" data-sufiks="{suf}">{w}{suf}</strong><span>{o}</span></li>' for w, suf, o in fakty[:3])

    oferta_slugi = [p for p, _, _ in OFERTA]
    start = (oferta_slugi.index(plik) + 1) if plik in oferta_slugi else 0
    inne = [oferta_slugi[(start + i) % len(oferta_slugi)] for i in range(3)]
    zobacz = "".join(f"""
        <a class="zobacz-karta ujawnij" href="/{DOKUMENTY[p][0]}" data-kursor data-tilt style="--opoznienie:{i * 90}ms">
          {kadr(GALERIE[DOKUMENTY[p][0]][0], "", 800, False)}
          <span class="zobacz-tekst"><small>0{i + 1}</small><strong>{DOKUMENTY[p][1]}</strong><span class="link-strzalka">Odkryj</span></span>
        </a>""" for i, p in enumerate(inne))
    tasma_dok = "".join(f"<span>{inline(h)}</span><i>✦</i>" for h in sekcje_h2) if not faq else ""
    nawigacja_sekcji = (f'<nav class="dok-pigulki" aria-label="Sekcje dokumentu"><div class="dok-pigulki-tor">{"".join(pigulki)}'
                        f'<i class="dok-pigulki-wskaznik" aria-hidden="true"></i></div></nav>') if pigulki else ""

    tresc = f"""
    <section class="dok-naglowek">
      <div class="dok-zdjecie"><div data-paralaksa="0.25">{img(galeria[0], 1800, "", "eager")}</div></div>
      <div class="dok-naglowek-tekst">
        <nav class="okruszki wejscie" aria-label="Ścieżka"><a href="/">Strona główna</a> <span aria-hidden="true">/</span> <span>{'Oferta' if rodzaj == 'oferta' else 'Informacje'}</span></nav>
        <h1 class="dziel">{tytul}</h1>
        <div class="dok-naglowek-dol wejscie">
          <button class="przycisk przycisk-jasny-na-ciemnym" data-otworz-czat>Zapytaj Lumi o szczegóły</button>
          <a class="przewin" href="#wstep"><i></i>Przewiń</a>
        </div>
      </div>
    </section>
    <section class="dok-wstep" id="wstep">
      <div class="dok-wstep-tekst ujawnij">
        <p class="nadtytul">{'Oferta gabinetu' if rodzaj == 'oferta' else 'Dokumentacja gabinetu'}</p>
        <p class="dok-lead">{wstep}</p>
        <ul class="dok-fakty">{fakty_html}</ul>
      </div>
      <div class="dok-kolaz">{kadr(galeria[1], "kolaz-duzy", 900)}{kadr(galeria[2], "kolaz-maly", 600)}</div>
    </section>
    {f'<div class="tasma tasma-dok" aria-hidden="true"><div class="tasma-tor">{tasma_dok}{tasma_dok}</div></div>' if tasma_dok else ''}
    {nawigacja_sekcji}
    <div class="dok-sekcje">{''.join(czesci)}</div>
    <section class="dok-cta">
      <div class="dok-cta-tlo"><div data-paralaksa="0.18">{img(galeria[-1], 1800)}</div></div>
      <div class="dok-cta-tekst ujawnij">
        <span class="dok-cta-awatar" data-sledzi>{lumi_svg()}</span>
        <h2 class="dziel">Masz pytanie? <em>Lumi odpowie</em> w kilka sekund.</h2>
        <p>Cena, przeciwwskazania, przygotowanie do zabiegu — zawsze z linkiem do źródła w dokumentacji.</p>
        <div class="hero-akcje"><button class="przycisk przycisk-jasny-na-ciemnym" data-otworz-czat>Porozmawiaj z Lumi</button>
          <button class="przycisk przycisk-zloty" data-start-karta>Przygotuj kartę klienta</button></div>
      </div>
    </section>
    <section class="sekcja zobacz">
      <div class="sekcja-naglowek ujawnij"><p class="nadtytul">Zobacz także</p><h2 class="dziel">Inne zabiegi <em>w Lumenii</em></h2></div>
      <div class="zobacz-siatka">{zobacz}</div>
    </section>"""
    return strona(tytul, tresc, slug, wstep)


def cennik_zakladki(tekst: str) -> str:
    """Zakładki z wybranymi pozycjami cennika na stronę główną (dane wprost z cennik.md)."""
    _, bloki = bloki_dokumentu(tekst, "cennik.md")
    zakladki, panele = [], []
    for i, b in enumerate(x for x in bloki if x["typ"] == "fragment" and x["h2"].startswith("Cennik — ")
                          and not x["h2"].endswith(("konsultacje", "bony i karnety"))):
        nazwa = b["h2"].replace("Cennik — ", "").replace(" (laser diodowy)", "")
        pozycje = [m for m in re.findall(r"^- (.+?) — (.+?)(?:\.|,.*)?$", b["tresc"], re.M)][:6]
        wiersze = "".join(f'<li class="pozycja"><span class="nazwa">{inline(n)}</span><span class="kropki"></span>'
                          f'<span class="cena">{inline(c)}</span></li>' for n, c in pozycje)
        zakladki.append(f'<button role="tab" aria-selected="{str(i == 0).lower()}" data-zakladka="{i}">{nazwa.capitalize()}</button>')
        panele.append(f'<ul class="cennik-lista" role="tabpanel" data-panel="{i}"{"" if i == 0 else " hidden"}>{wiersze}</ul>')
    return f'<div class="zakladki" role="tablist">{"".join(zakladki)}</div>{"".join(panele)}'


def faq_skrot(tekst: str, ile: int = 5) -> str:
    _, bloki = bloki_dokumentu(tekst, "faq.md")
    wybrane = [b for b in bloki if b["typ"] == "fragment"][:ile]
    return "".join(f'<details class="faq-pytanie"><summary>{inline(b["h2"])}</summary><div class="faq-odpowiedz">'
                   f'{md_html(b["tresc"])}<a class="link-strzalka" href="/faq#f{b["ids"][0][2]}">Zobacz w FAQ</a></div></details>'
                   for b in wybrane)


GALERIA_GLOWNA = ["serum", "powieka", "kamienie", "paznokcie", "krem", "spa", "kwiaty", "reczniki2", "usta", "orchidea"]
TASMA = ["Oczyszczanie wodorowe", "Laminacja brwi", "Masaż Kobido", "Depilacja laserowa", "Brwi pudrowe",
         "Lifting rzęs", "Radiofrekwencja", "Gorące kamienie", "Manicure hybrydowy", "Mezoterapia mikroigłowa"]


def tasma() -> str:
    return "".join(f"<span>{t}</span><i>✦</i>" for t in TASMA)


def strona_glowna(teksty: dict, statystyki: dict) -> str:
    karty = "".join(f"""
        <a class="oferta-karta ujawnij" href="/{DOKUMENTY[p][0]}" data-kursor data-tilt style="--opoznienie:{(i % 3) * 110}ms">
          <div class="oferta-zdjecie">{kadr(GALERIE[DOKUMENTY[p][0]][0], "", 800, False)}<span class="oferta-nr">0{i + 1}</span></div>
          <div class="oferta-tekst"><h3>{DOKUMENTY[p][1]}</h3><p>{opis}</p>
            <p class="oferta-dol"><span class="cena">{cena}</span><span class="link-strzalka">Szczegóły</span></p></div>
        </a>""" for i, (p, opis, cena) in enumerate(OFERTA))
    tresc = f"""
    <section class="hero">
      <div class="hero-tlo"><div data-paralaksa="0.3">{img("kosmetyki", 1800, "", "eager")}</div></div>
      <div class="hero-tekst">
        <p class="nadtytul wejscie">Kosmetologia estetyczna · Przykładowo</p>
        <h1 class="dziel">Pielęgnacja, która zaczyna się <em>od rozmowy</em>.</h1>
        <p class="wstep wejscie">Zabiegi na twarz, depilacja laserowa, makijaż permanentny, brwi i rzęsy. Zanim przyjdziesz, zapytaj Lumi o cenę, przeciwwskazania czy przygotowanie — i wypełnij kartę klienta w dwie minuty.</p>
        <div class="hero-akcje wejscie">
          <button class="przycisk" data-otworz-czat>Zapytaj Lumi</button>
          <button class="przycisk przycisk-jasny-na-ciemnym" data-start-karta>Przygotuj kartę klienta</button>
        </div>
      </div>
      <div class="hero-czat wejscie" aria-hidden="true">
        <div class="mini-naglowek"><span class="mini-awatar">{lumi_svg()}</span><span><strong>Lumi</strong><small>odpowiada na podstawie dokumentacji</small></span></div>
        <p class="mini-pyt">Czy w ciąży mogę zrobić depilację laserową?</p>
        <p class="mini-odp"><span class="pisanie" data-tekst="Nie — ciąża jest przeciwwskazaniem do depilacji laserowej. O kwalifikacji do zabiegu decyduje kosmetolog podczas konsultacji."></span><sup>1</sup></p>
        <p class="mini-zrodlo">źródło: depilacja.md#6 · Przeciwwskazania · score 0,71</p>
      </div>
    </section>

    <section class="liczby" aria-label="Lumi w liczbach">
      <div class="ujawnij"><strong data-licznik="{statystyki['zabiegi']}">0</strong><span>zabiegów w ofercie</span></div>
      <div class="ujawnij"><strong data-licznik="{statystyki['dokumenty']}">0</strong><span>dokumentów, z których odpowiada Lumi</span></div>
      <div class="ujawnij"><strong data-licznik="{statystyki['fragmenty']}">0</strong><span>fragmentów z podanym źródłem</span></div>
      <div class="ujawnij"><strong data-licznik="0" data-staly="0">0</strong><span>zapisanych odpowiedzi z karty klienta</span></div>
    </section>

    <div class="tasma" aria-hidden="true"><div class="tasma-tor">{tasma()}{tasma()}</div></div>

    <section id="oferta" class="sekcja">
      <div class="sekcja-naglowek ujawnij"><p class="nadtytul">Oferta</p><h2 class="dziel">Zabiegi dopasowane <em>do Ciebie</em></h2>
        <p>Każdy opis zawiera przebieg, efekty, przeciwwskazania i zalecenia — te same dokumenty, z których korzysta Lumi.</p></div>
      <div class="oferta">{karty}</div>
    </section>

    <section id="lumi" class="sekcja sekcja-ciemna">
      <div class="lumi-intro">
        <div class="lumi-scena ujawnij" aria-hidden="true"><div class="lumi-orbita"><i></i><i></i><i></i></div>{lumi_svg("lumi lumi-duza")}</div>
        <div class="sekcja-naglowek ujawnij"><p class="nadtytul">Poznaj Lumi</p><h2 class="dziel">Odpowiedzi ze źródłem, <em>nie z wyobraźni</em></h2>
          <p>Lumi to asystentka oparta na RAG: najpierw wyszukuje fragmenty dokumentacji gabinetu, a dopiero potem formułuje odpowiedź i wskazuje, skąd ją wzięła. Spokojna, rzeczowa — i zawsze mówi, skąd wie.</p></div>
      </div>
      <div class="potok ujawnij" aria-label="Jak powstaje odpowiedź Lumi">
        <div class="potok-linia" aria-hidden="true"><i></i><i></i><i></i></div>
        <ol class="potok-kroki">
          <li><span class="potok-ikona">?</span><h3>Pytanie</h3><p>„Ile kosztuje laminacja brwi?”</p></li>
          <li><span class="potok-ikona">⌕</span><h3>Wyszukiwanie</h3><p>{statystyki['fragmenty']} fragmentów, podobieństwo znaczeniowe (bge-m3)</p></li>
          <li><span class="potok-ikona">≡</span><h3>Źródła</h3><p>4 najbliższe fragmenty, np. <code>cennik.md#6</code></p></li>
          <li><span class="potok-ikona">✓</span><h3>Odpowiedź</h3><p>„160 zł <sup>[1]</sup>” — z linkiem do cennika</p></li>
        </ol>
      </div>
      <ol class="kroki">
        <li class="ujawnij"><span>1</span><h3>Zapytaj</h3><p>O cenę, przeciwwskazania, przygotowanie, zadatki czy odwoływanie wizyt. Kliknij numer źródła, aby przejść do właściwej sekcji dokumentacji.</p></li>
        <li class="ujawnij" style="--opoznienie:100ms"><span>2</span><h3>Wypełnij kartę</h3><p>Napisz, na jaki zabieg chcesz się umówić. Lumi zada pytania z karty klienta — odpowiadasz „tak” lub „nie”.</p></li>
        <li class="ujawnij" style="--opoznienie:200ms"><span>3</span><h3>Wydrukuj i podpisz</h3><p>Karta powstaje w Twojej przeglądarce. Przynieś ją na wizytę — omówisz ją z kosmetologiem i oboje ją podpiszecie.</p></li>
      </ol>
      <p class="uwaga-prywatnosc ujawnij">Odpowiedzi z karty klienta nie są wysyłane na serwer ani zapisywane. Lumi nie stawia diagnoz i nie kwalifikuje do zabiegu — decyzję podejmuje kosmetolog.</p>
      <div class="srodek ujawnij"><button class="przycisk przycisk-jasny-na-ciemnym" data-otworz-czat data-pelny>Otwórz rozmowę na pełnym ekranie</button></div>
    </section>

    <section id="cennik" class="sekcja cennik-sekcja">
      <div class="dwie-kolumny">
        <div class="ujawnij"><p class="nadtytul">Cennik</p><h2>Przejrzyste ceny</h2>
          <p>Wybrane pozycje z cennika. Pakiet 6 zabiegów depilacji laserowej w cenie 5, rabat 10% na drugi zabieg tego samego dnia.</p>
          <a class="przycisk przycisk-jasny" href="/cennik">Pełny cennik</a></div>
        <div class="cennik-karta ujawnij">{cennik_zakladki(teksty['cennik.md'])}</div>
      </div>
    </section>

    <section id="gabinet" class="sekcja gabinet">
      <div class="gabinet-zdjecia">{kadr("luk", "gabinet-duze", 900)}{kadr("twarz_zabieg", "zdjecie-male", 600)}</div>
      <div class="ujawnij"><p class="nadtytul">Gabinet</p><h2 class="dziel">Spokój, higiena i <em>czas dla Ciebie</em></h2>
        <p>Pracują u nas dyplomowane kosmetolożki, linergistka i stylistka paznokci. Narzędzia sterylizujemy w autoklawie, a pakiety otwieramy przy kliencie. Przed zabiegami aparaturowymi, peelingami chemicznymi, depilacją laserową i makijażem permanentnym zawsze rozmawiamy o przeciwwskazaniach.</p>
        <ul class="lista-ptaszki"><li>Konsultacja odliczana od ceny zabiegu</li><li>Wejście bez schodów, wnętrze dostępne dla wózków</li><li>Karta klienta do wypełnienia przed wizytą</li></ul>
        <a class="link-strzalka" href="/o-gabinecie">Więcej o gabinecie</a></div>
    </section>

    <section class="galeria" aria-label="Atmosfera gabinetu" data-przypnij>
      <div class="galeria-scena">
        <div class="galeria-naglowek ujawnij"><p class="nadtytul">Atmosfera</p><h2 class="dziel">Chwila tylko <em>dla siebie</em></h2>
          <p class="galeria-licznik" aria-hidden="true"><span data-galeria-nr>01</span> / {len(GALERIA_GLOWNA):02d}</p></div>
        <div class="galeria-tor" data-tor>{"".join(kadr(k, "galeria-kadr", 700, False) for k in GALERIA_GLOWNA)}</div>
        <div class="galeria-postep" aria-hidden="true"><i></i></div>
      </div>
    </section>

    <section id="faq" class="sekcja faq-sekcja">
      <div class="sekcja-naglowek ujawnij"><p class="nadtytul">FAQ</p><h2>Najczęstsze pytania</h2></div>
      <div class="faq-lista ujawnij">{faq_skrot(teksty['faq.md'])}</div>
      <p class="srodek ujawnij"><a class="przycisk przycisk-jasny" href="/faq">Wszystkie pytania</a> <button class="przycisk" data-otworz-czat>Zapytaj Lumi</button></p>
    </section>

    <section class="sekcja bony-pasek">
      <div class="bony-zdjecie"><div data-paralaksa="0.12">{img("prezent", 1200)}</div></div>
      <div class="bony-tekst ujawnij"><p class="nadtytul">Na prezent</p><h2>Bony podarunkowe i karnety</h2>
        <p>Bon kwotowy od 100 zł lub na wybrany zabieg, ważny 6 miesięcy. Karnety na serie zabiegów w niższej cenie.</p>
        <a class="przycisk przycisk-jasny-na-ciemnym" href="/bony-i-karnety">Zasady bonów i karnetów</a></div>
    </section>

    <section id="kontakt" class="sekcja kontakt">
      <div class="ujawnij"><p class="nadtytul">Kontakt</p><h2>Odwiedź nas</h2>
        <p>ul. Słoneczna 14 (wejście od podwórza)<br>00-000 Przykładowo</p>
        <p>tel. +48 000 000 000<br>kontakt@lumenia.example</p>
        <p class="drobne">Rezerwacja: telefonicznie, przez formularz online lub w recepcji. Zasady odwoływania wizyt: <a href="/regulamin#s-4-odwolywanie-i-zmiana-terminu-wizyty">regulamin §4</a>.</p></div>
      <div class="ujawnij"><h2 class="h2-maly">Godziny otwarcia</h2>
        <dl class="godziny"><dt>poniedziałek–piątek</dt><dd>9:00–20:00</dd><dt>sobota</dt><dd>9:00–15:00</dd><dt>niedziela i święta</dt><dd>nieczynne</dd></dl></div>
      <div class="mapa ujawnij" aria-hidden="true">
        <svg viewBox="0 0 300 220"><rect width="300" height="220" rx="18" fill="#efe4d9"/>
          <path d="M0 150 C80 130 120 170 300 120" stroke="#fff" stroke-width="16" fill="none"/>
          <path d="M90 0 L130 220" stroke="#fff" stroke-width="12"/><path d="M210 0 L190 220" stroke="#fff" stroke-width="8"/>
          <circle cx="150" cy="95" r="34" fill="#c48b7a" opacity=".18" class="mapa-puls"/>
          <path d="M150 62c-13 0-23 10-23 23 0 17 23 39 23 39s23-22 23-39c0-13-10-23-23-23zm0 31a8 8 0 1 1 0-16 8 8 0 0 1 0 16z" fill="#6b4f3f"/>
          <text x="150" y="150" text-anchor="middle" font-size="12" fill="#6b4f3f" font-family="Manrope, sans-serif">ul. Słoneczna 14</text></svg>
      </div>
    </section>"""
    return strona("Gabinet kosmetologii z asystentką AI", tresc, "")


def main():
    indeks = json.loads((DANE / "indeks.json").read_text(encoding="utf-8"))
    teksty = {p.name: p.read_text(encoding="utf-8") for p in sorted((DANE / "przetworzone").glob("*.md"))}
    url_fragmentu: dict[str, str] = {}

    for plik, tekst in teksty.items():
        (PUBLIC / f"{DOKUMENTY[plik][0]}.html").write_text(podstrona(plik, tekst, url_fragmentu), encoding="utf-8")

    # Kontrola zgodności: każdy fragment indeksu musi mieć swoją kotwicę z tą samą sekcją.
    sekcje = {fid: s for plik, tekst in teksty.items() for b in bloki_dokumentu(tekst, plik)[1]
              if b["typ"] == "fragment" for fid, s, _ in b["ids"]}
    for f in indeks["fragmenty"]:
        assert f["id"] in url_fragmentu, f"brak kotwicy dla {f['id']}"
        assert sekcje[f["id"]] == f["sekcja"], f"niezgodna sekcja {f['id']}: {sekcje[f['id']]} != {f['sekcja']}"

    karty = json.loads((DANE / "karty_klienta" / "karty.json").read_text(encoding="utf-8"))
    statystyki = {"zabiegi": len(karty["zabiegi"]), "dokumenty": len(teksty), "fragmenty": len(indeks["fragmenty"])}
    (PUBLIC / "index.html").write_text(strona_glowna(teksty, statystyki), encoding="utf-8")
    # Awatar Lumi jako osobny plik: favicon i miniatury przy dymkach czatu (z własną animacją iskry).
    animacja = ('<style>.lumi-iskra{transform-origin:52px 9.3px;animation:i 3.4s ease-in-out infinite}'
                '@keyframes i{0%,100%{transform:scale(.55);opacity:.5}50%{transform:scale(1.1) rotate(45deg);opacity:1}}</style>')
    (PUBLIC / "lumi.svg").write_text(lumi_svg().replace('<svg class="lumi"', '<svg xmlns="http://www.w3.org/2000/svg"', 1)
                                     .replace("<defs>", animacja + "<defs>", 1), encoding="utf-8")

    fragmenty = [{"id": f["id"], "plik": f["plik"], "sekcja": f["sekcja"], "tekst": f["tekst"], "url": url_fragmentu[f["id"]],
                  "e": [round(x, 5) for x in f["embedding"]]} for f in indeks["fragmenty"]]
    lib = WEB / "functions" / "_lib"
    lib.mkdir(parents=True, exist_ok=True)
    (lib / "indeks.json").write_text(json.dumps({"model_emb": indeks["model_emb"], "fragmenty": fragmenty},
                                                ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    (lib / "zabiegi.json").write_text(json.dumps([{"id": z["id"], "nazwa": z["nazwa"], "synonimy": z["synonimy"]}
                                                  for z in karty["zabiegi"]], ensure_ascii=False), encoding="utf-8")
    (PUBLIC / "dane").mkdir(exist_ok=True)
    (PUBLIC / "dane" / "karty.json").write_text(json.dumps(karty, ensure_ascii=False), encoding="utf-8")
    print(f"Podstron: {len(teksty)} + strona główna; fragmentów z kotwicą: {len(url_fragmentu)}/{len(indeks['fragmenty'])} (zgodne z indeksem)")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
