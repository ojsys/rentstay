from django.core.management.base import BaseCommand
from properties.models_location import State, LGA


class Command(BaseCommand):
    help = 'Populate database with all Nigerian states and LGAs'

    def handle(self, *args, **kwargs):
        self.stdout.write('Populating Nigerian States and LGAs...')

        # Complete Nigerian States and LGAs data
        nigeria_data = {
            'Abia': {
                'code': 'AB',
                'capital': 'Umuahia',
                'geo_zone': 'South East',
                'lgas': ['Aba North', 'Aba South', 'Arochukwu', 'Bende', 'Ikwuano', 'Isiala Ngwa North',
                        'Isiala Ngwa South', 'Isuikwuato', 'Obi Ngwa', 'Ohafia', 'Osisioma', 'Ugwunagbo',
                        'Ukwa East', 'Ukwa West', 'Umuahia North', 'Umuahia South', 'Umu Nneochi']
            },
            'Adamawa': {
                'code': 'AD',
                'capital': 'Yola',
                'geo_zone': 'North East',
                'lgas': ['Demsa', 'Fufure', 'Ganye', 'Gayuk', 'Gombi', 'Grie', 'Hong', 'Jada', 'Lamurde',
                        'Madagali', 'Maiha', 'Mayo Belwa', 'Michika', 'Mubi North', 'Mubi South', 'Numan',
                        'Shelleng', 'Song', 'Toungo', 'Yola North', 'Yola South']
            },
            'Akwa Ibom': {
                'code': 'AK',
                'capital': 'Uyo',
                'geo_zone': 'South South',
                'lgas': ['Abak', 'Eastern Obolo', 'Eket', 'Esit Eket', 'Essien Udim', 'Etim Ekpo', 'Etinan',
                        'Ibeno', 'Ibesikpo Asutan', 'Ibiono-Ibom', 'Ika', 'Ikono', 'Ikot Abasi', 'Ikot Ekpene',
                        'Ini', 'Itu', 'Mbo', 'Mkpat-Enin', 'Nsit-Atai', 'Nsit-Ibom', 'Nsit-Ubium', 'Obot Akara',
                        'Okobo', 'Onna', 'Oron', 'Oruk Anam', 'Udung-Uko', 'Ukanafun', 'Uruan', 'Urue-Offong/Oruko', 'Uyo']
            },
            'Anambra': {
                'code': 'AN',
                'capital': 'Awka',
                'geo_zone': 'South East',
                'lgas': ['Aguata', 'Anambra East', 'Anambra West', 'Anaocha', 'Awka North', 'Awka South',
                        'Ayamelum', 'Dunukofia', 'Ekwusigo', 'Idemili North', 'Idemili South', 'Ihiala',
                        'Njikoka', 'Nnewi North', 'Nnewi South', 'Ogbaru', 'Onitsha North', 'Onitsha South',
                        'Orumba North', 'Orumba South', 'Oyi']
            },
            'Bauchi': {
                'code': 'BA',
                'capital': 'Bauchi',
                'geo_zone': 'North East',
                'lgas': ['Alkaleri', 'Bauchi', 'Bogoro', 'Damban', 'Darazo', 'Dass', 'Gamawa', 'Ganjuwa',
                        'Giade', 'Itas/Gadau', 'Jama\'are', 'Katagum', 'Kirfi', 'Misau', 'Ningi', 'Shira',
                        'Tafawa Balewa', 'Toro', 'Warji', 'Zaki']
            },
            'Bayelsa': {
                'code': 'BY',
                'capital': 'Yenagoa',
                'geo_zone': 'South South',
                'lgas': ['Brass', 'Ekeremor', 'Kolokuma/Opokuma', 'Nembe', 'Ogbia', 'Sagbama', 'Southern Ijaw', 'Yenagoa']
            },
            'Benue': {
                'code': 'BE',
                'capital': 'Makurdi',
                'geo_zone': 'North Central',
                'lgas': ['Ado', 'Agatu', 'Apa', 'Buruku', 'Gboko', 'Guma', 'Gwer East', 'Gwer West', 'Katsina-Ala',
                        'Konshisha', 'Kwande', 'Logo', 'Makurdi', 'Obi', 'Ogbadibo', 'Ohimini', 'Oju', 'Okpokwu',
                        'Otukpo', 'Tarka', 'Ukum', 'Ushongo', 'Vandeikya']
            },
            'Borno': {
                'code': 'BO',
                'capital': 'Maiduguri',
                'geo_zone': 'North East',
                'lgas': ['Abadam', 'Askira/Uba', 'Bama', 'Bayo', 'Biu', 'Chibok', 'Damboa', 'Dikwa', 'Gubio',
                        'Guzamala', 'Gwoza', 'Hawul', 'Jere', 'Kaga', 'Kala/Balge', 'Konduga', 'Kukawa', 'Kwaya Kusar',
                        'Mafa', 'Magumeri', 'Maiduguri', 'Marte', 'Mobbar', 'Monguno', 'Ngala', 'Nganzai', 'Shani']
            },
            'Cross River': {
                'code': 'CR',
                'capital': 'Calabar',
                'geo_zone': 'South South',
                'lgas': ['Abi', 'Akamkpa', 'Akpabuyo', 'Bakassi', 'Bekwarra', 'Biase', 'Boki', 'Calabar Municipal',
                        'Calabar South', 'Etung', 'Ikom', 'Obanliku', 'Obubra', 'Obudu', 'Odukpani', 'Ogoja',
                        'Yakuur', 'Yala']
            },
            'Delta': {
                'code': 'DE',
                'capital': 'Asaba',
                'geo_zone': 'South South',
                'lgas': ['Aniocha North', 'Aniocha South', 'Bomadi', 'Burutu', 'Ethiope East', 'Ethiope West',
                        'Ika North East', 'Ika South', 'Isoko North', 'Isoko South', 'Ndokwa East', 'Ndokwa West',
                        'Okpe', 'Oshimili North', 'Oshimili South', 'Patani', 'Sapele', 'Udu', 'Ughelli North',
                        'Ughelli South', 'Ukwuani', 'Uvwie', 'Warri North', 'Warri South', 'Warri South West']
            },
            'Ebonyi': {
                'code': 'EB',
                'capital': 'Abakaliki',
                'geo_zone': 'South East',
                'lgas': ['Abakaliki', 'Afikpo North', 'Afikpo South', 'Ebonyi', 'Ezza North', 'Ezza South',
                        'Ikwo', 'Ishielu', 'Ivo', 'Izzi', 'Ohaozara', 'Ohaukwu', 'Onicha']
            },
            'Edo': {
                'code': 'ED',
                'capital': 'Benin City',
                'geo_zone': 'South South',
                'lgas': ['Akoko-Edo', 'Egor', 'Esan Central', 'Esan North-East', 'Esan South-East', 'Esan West',
                        'Etsako Central', 'Etsako East', 'Etsako West', 'Igueben', 'Ikpoba Okha', 'Orhionmwon',
                        'Oredo', 'Ovia North-East', 'Ovia South-West', 'Owan East', 'Owan West', 'Uhunmwonde']
            },
            'Ekiti': {
                'code': 'EK',
                'capital': 'Ado Ekiti',
                'geo_zone': 'South West',
                'lgas': ['Ado Ekiti', 'Efon', 'Ekiti East', 'Ekiti South-West', 'Ekiti West', 'Emure', 'Gbonyin',
                        'Ido Osi', 'Ijero', 'Ikere', 'Ikole', 'Ilejemeje', 'Irepodun/Ifelodun', 'Ise/Orun',
                        'Moba', 'Oye']
            },
            'Enugu': {
                'code': 'EN',
                'capital': 'Enugu',
                'geo_zone': 'South East',
                'lgas': ['Aninri', 'Awgu', 'Enugu East', 'Enugu North', 'Enugu South', 'Ezeagu', 'Igbo Etiti',
                        'Igbo Eze North', 'Igbo Eze South', 'Isi Uzo', 'Nkanu East', 'Nkanu West', 'Nsukka',
                        'Oji River', 'Udenu', 'Udi', 'Uzo Uwani']
            },
            'FCT': {
                'code': 'FC',
                'capital': 'Abuja',
                'geo_zone': 'North Central',
                'lgas': ['Abaji', 'Abuja Municipal', 'Bwari', 'Gwagwalada', 'Kuje', 'Kwali']
            },
            'Gombe': {
                'code': 'GO',
                'capital': 'Gombe',
                'geo_zone': 'North East',
                'lgas': ['Akko', 'Balanga', 'Billiri', 'Dukku', 'Funakaye', 'Gombe', 'Kaltungo', 'Kwami',
                        'Nafada', 'Shongom', 'Yamaltu/Deba']
            },
            'Imo': {
                'code': 'IM',
                'capital': 'Owerri',
                'geo_zone': 'South East',
                'lgas': ['Aboh Mbaise', 'Ahiazu Mbaise', 'Ehime Mbano', 'Ezinihitte', 'Ideato North', 'Ideato South',
                        'Ihitte/Uboma', 'Ikeduru', 'Isiala Mbano', 'Isu', 'Mbaitoli', 'Ngor Okpala', 'Njaba',
                        'Nkwerre', 'Nwangele', 'Obowo', 'Oguta', 'Ohaji/Egbema', 'Okigwe', 'Onuimo', 'Orlu',
                        'Orsu', 'Oru East', 'Oru West', 'Owerri Municipal', 'Owerri North', 'Owerri West']
            },
            'Jigawa': {
                'code': 'JI',
                'capital': 'Dutse',
                'geo_zone': 'North West',
                'lgas': ['Auyo', 'Babura', 'Biriniwa', 'Birnin Kudu', 'Buji', 'Dutse', 'Gagarawa', 'Garki',
                        'Gumel', 'Guri', 'Gwaram', 'Gwiwa', 'Hadejia', 'Jahun', 'Kafin Hausa', 'Kaugama',
                        'Kazaure', 'Kiri Kasama', 'Kiyawa', 'Maigatari', 'Malam Madori', 'Miga', 'Ringim',
                        'Roni', 'Sule Tankarkar', 'Taura', 'Yankwashi']
            },
            'Kaduna': {
                'code': 'KD',
                'capital': 'Kaduna',
                'geo_zone': 'North West',
                'lgas': ['Birnin Gwari', 'Chikun', 'Giwa', 'Igabi', 'Ikara', 'Jaba', 'Jema\'a', 'Kachia',
                        'Kaduna North', 'Kaduna South', 'Kagarko', 'Kajuru', 'Kaura', 'Kauru', 'Kubau',
                        'Kudan', 'Lere', 'Makarfi', 'Sabon Gari', 'Sanga', 'Soba', 'Zangon Kataf', 'Zaria']
            },
            'Kano': {
                'code': 'KN',
                'capital': 'Kano',
                'geo_zone': 'North West',
                'lgas': ['Ajingi', 'Albasu', 'Bagwai', 'Bebeji', 'Bichi', 'Bunkure', 'Dala', 'Dambatta', 'Dawakin Kudu',
                        'Dawakin Tofa', 'Doguwa', 'Fagge', 'Gabasawa', 'Garko', 'Garun Mallam', 'Gaya', 'Gezawa',
                        'Gwale', 'Gwarzo', 'Kabo', 'Kano Municipal', 'Karaye', 'Kibiya', 'Kiru', 'Kumbotso', 'Kunchi',
                        'Kura', 'Madobi', 'Makoda', 'Minjibir', 'Nasarawa', 'Rano', 'Rimin Gado', 'Rogo', 'Shanono',
                        'Sumaila', 'Takai', 'Tarauni', 'Tofa', 'Tsanyawa', 'Tudun Wada', 'Ungogo', 'Warawa', 'Wudil']
            },
            'Katsina': {
                'code': 'KT',
                'capital': 'Katsina',
                'geo_zone': 'North West',
                'lgas': ['Bakori', 'Batagarawa', 'Batsari', 'Baure', 'Bindawa', 'Charanchi', 'Dandume', 'Danja',
                        'Dan Musa', 'Daura', 'Dutsi', 'Dutsin Ma', 'Faskari', 'Funtua', 'Ingawa', 'Jibia', 'Kafur',
                        'Kaita', 'Kankara', 'Kankia', 'Katsina', 'Kurfi', 'Kusada', 'Mai\'Adua', 'Malumfashi',
                        'Mani', 'Mashi', 'Matazu', 'Musawa', 'Rimi', 'Sabuwa', 'Safana', 'Sandamu', 'Zango']
            },
            'Kebbi': {
                'code': 'KE',
                'capital': 'Birnin Kebbi',
                'geo_zone': 'North West',
                'lgas': ['Aleiro', 'Arewa Dandi', 'Argungu', 'Augie', 'Bagudo', 'Birnin Kebbi', 'Bunza', 'Dandi',
                        'Fakai', 'Gwandu', 'Jega', 'Kalgo', 'Koko/Besse', 'Maiyama', 'Ngaski', 'Sakaba', 'Shanga',
                        'Suru', 'Wasagu/Danko', 'Yauri', 'Zuru']
            },
            'Kogi': {
                'code': 'KO',
                'capital': 'Lokoja',
                'geo_zone': 'North Central',
                'lgas': ['Adavi', 'Ajaokuta', 'Ankpa', 'Bassa', 'Dekina', 'Ibaji', 'Idah', 'Igalamela Odolu',
                        'Ijumu', 'Kabba/Bunu', 'Kogi', 'Lokoja', 'Mopa Muro', 'Ofu', 'Ogori/Magongo', 'Okehi',
                        'Okene', 'Olamaboro', 'Omala', 'Yagba East', 'Yagba West']
            },
            'Kwara': {
                'code': 'KW',
                'capital': 'Ilorin',
                'geo_zone': 'North Central',
                'lgas': ['Asa', 'Baruten', 'Edu', 'Ekiti', 'Ifelodun', 'Ilorin East', 'Ilorin South', 'Ilorin West',
                        'Irepodun', 'Isin', 'Kaiama', 'Moro', 'Offa', 'Oke Ero', 'Oyun', 'Pategi']
            },
            'Lagos': {
                'code': 'LA',
                'capital': 'Ikeja',
                'geo_zone': 'South West',
                'lgas': ['Agege', 'Ajeromi-Ifelodun', 'Alimosho', 'Amuwo-Odofin', 'Apapa', 'Badagry', 'Epe',
                        'Eti Osa', 'Ibeju-Lekki', 'Ifako-Ijaiye', 'Ikeja', 'Ikorodu', 'Kosofe', 'Lagos Island',
                        'Lagos Mainland', 'Mushin', 'Ojo', 'Oshodi-Isolo', 'Shomolu', 'Surulere']
            },
            'Nasarawa': {
                'code': 'NA',
                'capital': 'Lafia',
                'geo_zone': 'North Central',
                'lgas': ['Akwanga', 'Awe', 'Doma', 'Karu', 'Keana', 'Keffi', 'Kokona', 'Lafia', 'Nasarawa',
                        'Nasarawa Egon', 'Obi', 'Toto', 'Wamba']
            },
            'Niger': {
                'code': 'NI',
                'capital': 'Minna',
                'geo_zone': 'North Central',
                'lgas': ['Agaie', 'Agwara', 'Bida', 'Borgu', 'Bosso', 'Chanchaga', 'Edati', 'Gbako', 'Gurara',
                        'Katcha', 'Kontagora', 'Lapai', 'Lavun', 'Magama', 'Mariga', 'Mashegu', 'Mokwa', 'Moya',
                        'Paikoro', 'Rafi', 'Rijau', 'Shiroro', 'Suleja', 'Tafa', 'Wushishi']
            },
            'Ogun': {
                'code': 'OG',
                'capital': 'Abeokuta',
                'geo_zone': 'South West',
                'lgas': ['Abeokuta North', 'Abeokuta South', 'Ado-Odo/Ota', 'Egbado North', 'Egbado South',
                        'Ewekoro', 'Ifo', 'Ijebu East', 'Ijebu North', 'Ijebu North East', 'Ijebu Ode', 'Ikenne',
                        'Imeko Afon', 'Ipokia', 'Obafemi Owode', 'Odeda', 'Odogbolu', 'Ogun Waterside', 'Remo North', 'Shagamu']
            },
            'Ondo': {
                'code': 'ON',
                'capital': 'Akure',
                'geo_zone': 'South West',
                'lgas': ['Akoko North-East', 'Akoko North-West', 'Akoko South-West', 'Akoko South-East', 'Akure North',
                        'Akure South', 'Ese Odo', 'Idanre', 'Ifedore', 'Ilaje', 'Ile Oluji/Okeigbo', 'Irele',
                        'Odigbo', 'Okitipupa', 'Ondo East', 'Ondo West', 'Ose', 'Owo']
            },
            'Osun': {
                'code': 'OS',
                'capital': 'Osogbo',
                'geo_zone': 'South West',
                'lgas': ['Atakunmosa East', 'Atakunmosa West', 'Aiyedaade', 'Aiyedire', 'Boluwaduro', 'Boripe',
                        'Ede North', 'Ede South', 'Ife Central', 'Ife East', 'Ife North', 'Ife South', 'Egbedore',
                        'Ejigbo', 'Ifedayo', 'Ifelodun', 'Ila', 'Ilesa East', 'Ilesa West', 'Irepodun', 'Irewole',
                        'Isokan', 'Iwo', 'Obokun', 'Odo Otin', 'Ola Oluwa', 'Olorunda', 'Oriade', 'Orolu', 'Osogbo']
            },
            'Oyo': {
                'code': 'OY',
                'capital': 'Ibadan',
                'geo_zone': 'South West',
                'lgas': ['Afijio', 'Akinyele', 'Atiba', 'Atisbo', 'Egbeda', 'Ibadan North', 'Ibadan North-East',
                        'Ibadan North-West', 'Ibadan South-East', 'Ibadan South-West', 'Ibarapa Central',
                        'Ibarapa East', 'Ibarapa North', 'Ido', 'Irepo', 'Iseyin', 'Itesiwaju', 'Iwajowa',
                        'Kajola', 'Lagelu', 'Ogbomosho North', 'Ogbomosho South', 'Ogo Oluwa', 'Olorunsogo',
                        'Oluyole', 'Ona Ara', 'Orelope', 'Ori Ire', 'Oyo East', 'Oyo West', 'Saki East',
                        'Saki West', 'Surulere']
            },
            'Plateau': {
                'code': 'PL',
                'capital': 'Jos',
                'geo_zone': 'North Central',
                'lgas': ['Barkin Ladi', 'Bassa', 'Bokkos', 'Jos East', 'Jos North', 'Jos South', 'Kanam',
                        'Kanke', 'Langtang North', 'Langtang South', 'Mangu', 'Mikang', 'Pankshin', 'Qua\'an Pan',
                        'Riyom', 'Shendam', 'Wase']
            },
            'Rivers': {
                'code': 'RI',
                'capital': 'Port Harcourt',
                'geo_zone': 'South South',
                'lgas': ['Abua/Odual', 'Ahoada East', 'Ahoada West', 'Akuku-Toru', 'Andoni', 'Asari-Toru', 'Bonny',
                        'Degema', 'Eleme', 'Emohua', 'Etche', 'Gokana', 'Ikwerre', 'Khana', 'Obio/Akpor',
                        'Ogba/Egbema/Ndoni', 'Ogu/Bolo', 'Okrika', 'Omuma', 'Opobo/Nkoro', 'Oyigbo',
                        'Port Harcourt', 'Tai']
            },
            'Sokoto': {
                'code': 'SO',
                'capital': 'Sokoto',
                'geo_zone': 'North West',
                'lgas': ['Binji', 'Bodinga', 'Dange Shuni', 'Gada', 'Goronyo', 'Gudu', 'Gwadabawa', 'Illela',
                        'Isa', 'Kebbe', 'Kware', 'Rabah', 'Sabon Birni', 'Shagari', 'Silame', 'Sokoto North',
                        'Sokoto South', 'Tambuwal', 'Tangaza', 'Tureta', 'Wamako', 'Wurno', 'Yabo']
            },
            'Taraba': {
                'code': 'TA',
                'capital': 'Jalingo',
                'geo_zone': 'North East',
                'lgas': ['Ardo Kola', 'Bali', 'Donga', 'Gashaka', 'Gassol', 'Ibi', 'Jalingo', 'Karim Lamido',
                        'Kumi', 'Lau', 'Sardauna', 'Takum', 'Ussa', 'Wukari', 'Yorro', 'Zing']
            },
            'Yobe': {
                'code': 'YO',
                'capital': 'Damaturu',
                'geo_zone': 'North East',
                'lgas': ['Bade', 'Bursari', 'Damaturu', 'Fika', 'Fune', 'Geidam', 'Gujba', 'Gulani', 'Jakusko',
                        'Karasuwa', 'Machina', 'Nangere', 'Nguru', 'Potiskum', 'Tarmuwa', 'Yunusari', 'Yusufari']
            },
            'Zamfara': {
                'code': 'ZA',
                'capital': 'Gusau',
                'geo_zone': 'North West',
                'lgas': ['Anka', 'Bakura', 'Birnin Magaji/Kiyaw', 'Bukkuyum', 'Bungudu', 'Gummi', 'Gusau',
                        'Kaura Namoda', 'Maradun', 'Maru', 'Shinkafi', 'Talata Mafara', 'Chafe', 'Zurmi']
            },
        }

        created_states = 0
        created_lgas = 0

        for state_name, state_info in nigeria_data.items():
            # Create or get state
            state, state_created = State.objects.get_or_create(
                name=state_name,
                defaults={
                    'code': state_info['code'],
                    'capital': state_info['capital'],
                    'geo_zone': state_info['geo_zone']
                }
            )

            if state_created:
                created_states += 1
                self.stdout.write(self.style.SUCCESS(f'Created state: {state_name}'))

            # Create LGAs for this state
            for lga_name in state_info['lgas']:
                lga, lga_created = LGA.objects.get_or_create(
                    name=lga_name,
                    state=state
                )

                if lga_created:
                    created_lgas += 1

        self.stdout.write(self.style.SUCCESS(
            f'\nCompleted! Created {created_states} states and {created_lgas} LGAs'
        ))
        self.stdout.write(self.style.SUCCESS(
            f'Total in database: {State.objects.count()} states, {LGA.objects.count()} LGAs'
        ))
