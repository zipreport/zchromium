// The photos and their licences. The page prints a credit at each photo and the list at the end from this.
const PHOTOS = {
 "ribeira-evening": {
  "title": "2025-07-30 View from the Dom Luís I Bridge 3",
  "by": "Alexkom000",
  "year": 2025,
  "license": "CC BY 4.0",
  "deed": "https://creativecommons.org/licenses/by/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:2025-07-30_View_from_the_Dom_Lu%C3%ADs_I_Bridge_3.jpg"
 },
 "ribeira": {
  "title": "View of Ribeira (28)",
  "by": "Krzysztof Golik",
  "year": 2020,
  "license": "CC BY-SA 4.0",
  "deed": "https://creativecommons.org/licenses/by-sa/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:View_of_Ribeira_(28).jpg"
 },
 "bridge": {
  "title": "2025-08-07 Dom Luís I Bridge 1",
  "by": "Alexkom000",
  "year": 2025,
  "license": "CC BY 4.0",
  "deed": "https://creativecommons.org/licenses/by/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:2025-08-07_Dom_Lu%C3%ADs_I_Bridge_1.jpg"
 },
 "lane": {
  "title": "Rua de Sant'Ana in Porto (1)",
  "by": "Krzysztof Golik",
  "year": 2020,
  "license": "CC BY-SA 4.0",
  "deed": "https://creativecommons.org/licenses/by-sa/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:Rua_de_Sant%27Ana_in_Porto_(1).jpg"
 },
 "knocker": {
  "title": "Door knocker in Porto 01",
  "by": "Bernard Gagnon",
  "year": 2025,
  "license": "CC BY 4.0",
  "deed": "https://creativecommons.org/licenses/by/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:Door_knocker_in_Porto_01.jpg"
 },
 "trams": {
  "title": "Tranvías no Porto",
  "by": "Bene Riobó",
  "year": 2018,
  "license": "CC BY-SA 4.0",
  "deed": "https://creativecommons.org/licenses/by-sa/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:Tranv%C3%ADas_no_Porto.jpg"
 },
 "almas": {
  "title": "Azulejo facade of the Capela das Almas in Porto (3)",
  "by": "Krzysztof Golik",
  "year": 2020,
  "license": "CC BY-SA 4.0",
  "deed": "https://creativecommons.org/licenses/by-sa/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:Azulejo_facade_of_the_Capela_das_Almas_in_Porto_(3).jpg"
 },
 "sao-bento": {
  "title": "Estación de tren São Bento, Oporto, Portugal, 2019-06-02, DD 05",
  "by": "Diego Delso",
  "year": 2019,
  "license": "CC BY-SA 4.0",
  "deed": "https://creativecommons.org/licenses/by-sa/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:Estaci%C3%B3n_de_tren_S%C3%A3o_Bento,_Oporto,_Portugal,_2019-06-02,_DD_05.jpg"
 },
 "carriage": {
  "title": "Porto April 2019-13",
  "by": "Alvesgaspar",
  "year": 2019,
  "license": "CC BY-SA 4.0",
  "deed": "https://creativecommons.org/licenses/by-sa/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:Porto_April_2019-13.jpg"
 },
 "clerigos": {
  "title": "Iglesia de los Clérigos, Oporto, Portugal, 2019-06-02, DD 03",
  "by": "Diego Delso",
  "year": 2019,
  "license": "CC BY-SA 4.0",
  "deed": "https://creativecommons.org/licenses/by-sa/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:Iglesia_de_los_Cl%C3%A9rigos,_Oporto,_Portugal,_2019-06-02,_DD_03.jpg"
 },
 "tower": {
  "title": "Porto April 2019-1",
  "by": "Alvesgaspar",
  "year": 2019,
  "license": "CC BY-SA 4.0",
  "deed": "https://creativecommons.org/licenses/by-sa/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:Porto_April_2019-1.jpg"
 },
 "lello": {
  "title": "Escadaria e vitral Livraria Lello",
  "by": "Editor1906",
  "year": 2021,
  "license": "CC BY-SA 4.0",
  "deed": "https://creativecommons.org/licenses/by-sa/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:Escadaria_e_vitral_Livraria_Lello.jpg"
 },
 "barrels": {
  "title": "Vila Nova de Gaia-Barriques de vins millésimés-20140910",
  "by": "Daniel VILLAFRUELA",
  "year": 2014,
  "license": "CC BY-SA 4.0",
  "deed": "https://creativecommons.org/licenses/by-sa/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:Vila_Nova_de_Gaia-Barriques_de_vins_mill%C3%A9sim%C3%A9s-20140910.jpg"
 },
 "terraces": {
  "title": "Alto Douro Vinhateiro - Zona de Pinhão (1)",
  "by": "Concierge.2C",
  "year": 2011,
  "license": "CC BY-SA 3.0",
  "deed": "https://creativecommons.org/licenses/by-sa/3.0",
  "source": "https://commons.wikimedia.org/wiki/File:Alto_Douro_Vinhateiro_-_Zona_de_Pinh%C3%A3o_(1).jpg"
 },
 "autumn": {
  "title": "Douro Vinhateiro no Outono",
  "by": "D.carvalho93",
  "year": 2017,
  "license": "CC BY-SA 4.0",
  "deed": "https://creativecommons.org/licenses/by-sa/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:Douro_Vinhateiro_no_Outono.jpg"
 },
 "grapes": {
  "title": "Douro wine grapes ripe for the harvest",
  "by": "Rosino",
  "year": 2010,
  "license": "CC BY-SA 2.0",
  "deed": "https://creativecommons.org/licenses/by-sa/2.0",
  "source": "https://commons.wikimedia.org/wiki/File:Douro_wine_grapes_ripe_for_the_harvest.jpg"
 },
 "lighthouse": {
  "title": "Felgueiras Lighthouse (37151296515)",
  "by": "Deensel",
  "year": 2017,
  "license": "CC BY 2.0",
  "deed": "https://creativecommons.org/licenses/by/2.0",
  "source": "https://commons.wikimedia.org/wiki/File:Felgueiras_Lighthouse_(37151296515).jpg"
 },
 "rocks": {
  "title": "Praia do Castelo do Queijo (6)",
  "by": "Krzysztof Golik",
  "year": 2020,
  "license": "CC BY-SA 4.0",
  "deed": "https://creativecommons.org/licenses/by-sa/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:Praia_do_Castelo_do_Queijo_(6).jpg"
 },
 "gull": {
  "title": "Gaviota patiamarilla (Larus michahellis), Oporto, Portugal, 2012-05-09, DD 02",
  "by": "Diego Delso",
  "year": 2012,
  "license": "CC BY-SA 3.0",
  "deed": "https://creativecommons.org/licenses/by-sa/3.0",
  "source": "https://commons.wikimedia.org/wiki/File:Gaviota_patiamarilla_(Larus_michahellis),_Oporto,_Portugal,_2012-05-09,_DD_02.JPG"
 },
 "francesinha": {
  "title": "Francesinha at O Afonso (51706945083)",
  "by": "Bex Walton from London, England",
  "year": 2021,
  "license": "CC BY 2.0",
  "deed": "https://creativecommons.org/licenses/by/2.0",
  "source": "https://commons.wikimedia.org/wiki/File:Francesinha_at_O_Afonso_(51706945083).jpg"
 },
 "musica": {
  "title": "Casa da Música au soleil couchant, 2026-12-10",
  "by": "Alex Sirac",
  "year": 2026,
  "license": "CC BY 4.0",
  "deed": "https://creativecommons.org/licenses/by/4.0",
  "source": "https://commons.wikimedia.org/wiki/File:Casa_da_M%C3%BAsica_au_soleil_couchant,_2026-12-10.jpg"
 },
 "funicular": {
  "title": "Funicular dos Guindais, Oporto, Portugal, 2012-05-09, DD 01",
  "by": "Diego Delso",
  "year": 2012,
  "license": "CC BY-SA 3.0",
  "deed": "https://creativecommons.org/licenses/by-sa/3.0",
  "source": "https://commons.wikimedia.org/wiki/File:Funicular_dos_Guindais,_Oporto,_Portugal,_2012-05-09,_DD_01.JPG"
 },
 "sunset": {
  "title": "Vista de Oporto desde el puente D. Luis I, Portugal, 2012-05-09, DD 01",
  "by": "Diego Delso",
  "year": 2012,
  "license": "CC BY-SA 3.0",
  "deed": "https://creativecommons.org/licenses/by-sa/3.0",
  "source": "https://commons.wikimedia.org/wiki/File:Vista_de_Oporto_desde_el_puente_D._Luis_I,_Portugal,_2012-05-09,_DD_01.JPG"
 },
 "arrow": {
  "title": "Freccia del cammino di santiago",
  "by": "Aracuano",
  "year": 2007,
  "license": "CC BY-SA 3.0",
  "deed": "https://creativecommons.org/licenses/by-sa/3.0",
  "source": "https://commons.wikimedia.org/wiki/File:Freccia_del_cammino_di_santiago.JPG"
 }
};
