"""
Fluent, natural, friend-style 6-language responses and craft explanations
for LokSetu AI Sahayak (English, Hindi, Marathi, Gujarati, Bengali, Tamil).
"""

import re
from typing import Any, Dict, Tuple

CRAFT_LOCALIZED: Dict[str, Dict[str, Dict[str, str]]] = {
    "Wardha Bamboo Crafts": {
        "en": {
            "craft_name": "Wardha Bamboo Crafts",
            "district": "Wardha",
            "gi_info": "Wardha and Seloo Tribal Bamboo Artisan Cluster",
            "what_it_is": "Handmade bamboo baskets, trays, and eco-friendly home decor crafted in Wardha.",
            "how_it_is_made": "Artisans in Wardha and Seloo carefully split, dry, and hand-weave local bamboo strips without harsh chemicals.",
            "why_special": "It is 100 percent natural, strong, lightweight, and directly supports rural artisan families.",
        },
        "hi": {
            "craft_name": "वर्धा बांस शिल्प",
            "district": "वर्धा",
            "gi_info": "वर्धा और सेलू जनजातीय बांस कारीगर समूह",
            "what_it_is": "वर्धा में हाथ से बनी मजबूत बांस की टोकरियाँ, ट्रे और घर सजाने की सुंदर चीज़ें।",
            "how_it_is_made": "वर्धा और सेलू के कारीगर बिना किसी केमिकल के स्थानीय बांस को चीरकर, सुखाकर और हाथ से बुनकर इसे बनाते हैं।",
            "why_special": "यह पूरी तरह प्राकृतिक, हल्का और टिकाऊ है, और इससे ग्रामीण कारीगर परिवारों को सीधा सहारा मिलता है।",
        },
        "mr": {
            "craft_name": "वर्धा बांबू हस्तकला",
            "district": "वर्धा",
            "gi_info": "वर्धा आणि सेलू आदिवासी बांबू कारागीर समूह",
            "what_it_is": "वर्ध्यात हाताने विणलेल्या बांबूच्या टोपल्या, ट्रे आणि पर्यावरणपूरक घरसजावटीच्या वस्तू.",
            "how_it_is_made": "वर्धा आणि सेलूचे कारागीर कोणतेही रसायन न वापरता स्थानिक बांबूच्या कामट्या तासून, वाळवून हाताने सुंदर विणकाम करतात.",
            "why_special": "ही कला पूर्णपणे नैसर्गिक, हलकी आणि मजबूत असून ग्रामीण कारागीर कुटुंबांना थेट रोजगार देते.",
        },
        "gu": {
            "craft_name": "વર્ધા વાંસ હસ્તકલા",
            "district": "વર્ધા",
            "gi_info": "વર્ધા અને સેલૂ આદિવાસી વાંસ કારીગર ક્લસ્ટર",
            "what_it_is": "વર્ધામાં હાથથી બનાવેલી વાંસની ટોપલીઓ, ટ્રે અને ઘર સજાવટની ઇકો-ફ્રેન્ડલી વસ્તુઓ.",
            "how_it_is_made": "વર્ધા અને સેલૂના કારીગરો કોઈ પણ કેમિકલ વગર સ્થાનિક વાંસને ચીરીને, સૂકવીને હાથથી ગૂંથીને આ વસ્તુ બનાવે છે.",
            "why_special": "આ સંપૂર્ણપણે કુદરતી, હળવું અને ટકાઉ છે અને ગામડાના કારીગર પરિવારોને સીધી મદદ કરે છે.",
        },
        "bn": {
            "craft_name": "ওয়ার্ধা বাঁশ শিল্প",
            "district": "ওয়ার্ধা",
            "gi_info": "ওয়ার্ধা ও সেলু উপজাতীয় বাঁশ কারিগর গোষ্ঠী",
            "what_it_is": "ওয়ার্ধায় হাতে তৈরি পরিবেশবান্ধব বাঁশের ঝুড়ি, ট্রে এবং ঘর সাজানোর সুন্দর সামগ্রী।",
            "how_it_is_made": "ওয়ার্ধা ও সেলুর কারিগররা কোনো রাসায়নিক ছাড়াই স্থানীয় বাঁশ চিরে, রোদে শুকিয়ে যত্ন করে হাতে বুনন করেন।",
            "why_special": "এটি সম্পূর্ণ প্রাকৃতিক, হালকা ও টেকসই এবং সরাসরি গ্রামীণ কারিগর পরিবারগুলোর আয় বাড়ায়।",
        },
        "ta": {
            "craft_name": "வர்தா மூங்கில் கைவினை",
            "district": "வர்தா",
            "gi_info": "வர்தா மற்றும் செலூ பழங்குடி மூங்கில் கலைஞர் குழுமம்",
            "what_it_is": "வர்தாவில் கைகளால் செய்யப்பட்ட மூங்கில் கூடைகள், தட்டுகள் மற்றும் இயற்கை வீட்டு அலங்காரப் பொருட்கள்.",
            "how_it_is_made": "வர்தா மற்றும் செலூ கைவினைஞர்கள் எந்த ரசாயனமும் இல்லாமல் உள்ளூர் மூங்கிலைச் சீவி, உலர்த்தி, கைகளால் பின்னுகிறார்கள்.",
            "why_special": "இது முழுமையாக இயற்கையானது, எடை குறைந்தது, நீடித்து உழைப்பது மற்றும் கிராமப்புற கலைஞர் குடும்பங்களுக்கு நேரடி வருமானம் தருகிறது.",
        },
    },
    "Bhandara Karvati Kathi Sarees": {
        "en": {
            "craft_name": "Bhandara Karvati Kathi Saree",
            "district": "Bhandara",
            "gi_info": "GI Registered Craft Application 390, Mohadi and Pauni Cluster",
            "what_it_is": "An authentic handwoven Tussar silk saree from Bhandara with the classic saw-tooth Karvati border.",
            "how_it_is_made": "Master weavers in Mohadi and Pauni weave pure Tussar silk on traditional looms using natural dyes over several days.",
            "why_special": "It holds official GI tag protection under Application 390, guaranteeing genuine Vidarbha silk heritage.",
        },
        "hi": {
            "craft_name": "भंडारा करवती काठी साड़ी",
            "district": "भंडारा",
            "gi_info": "जीआई पंजीकृत शिल्प आवेदन 390, मोहाडी और पौनी क्लस्टर",
            "what_it_is": "भंडारा की प्रसिद्ध हाथ से बुनी तसर सिल्क साड़ी, जिसमें खास आरी के दांत जैसी करवती किनारी होती है।",
            "how_it_is_made": "मोहाडी और पौनी के बुनकर कई दिनों की मेहनत से पारंपरिक करघे पर प्राकृतिक रंगों और शुद्ध तसर रेशम से इसे बुनते हैं।",
            "why_special": "इसे जीआई टैग 390 की आधिकारिक सुरक्षा मिली है, जो इसकी असली विदर्भ विरासत की पहचान है।",
        },
        "mr": {
            "craft_name": "भंडारा करवती काठी साडी",
            "district": "भंडारा",
            "gi_info": "जीआय नोंदणीकृत कला अर्ज क्रमांक 390, मोहाडी आणि पवनी समूह",
            "what_it_is": "भंडारा जिल्ह्यातील अस्सल हातमागावरची टसर सिल्क साडी, जिच्या काठावर करवतीच्या दातांसारखी सुंदर नक्षी असते.",
            "how_it_is_made": "मोहाडी आणि पवनी येथील कुशल विणकर अनेक दिवसांच्या मेहनतीने पारंपरिक मागावर नैसर्गिक रंगांचा वापर करून ही साडी विणतात.",
            "why_special": "या साडीला जीआय टॅग 390 चा अधिकृत दर्जा आहे, ज्यामुळे अस्सल विदर्भ रेशीम परंपरेची खात्री मिळते.",
        },
        "gu": {
            "craft_name": "ભંડારા કરવતી કાઠી સાડી",
            "district": "ભંડારા",
            "gi_info": "જીઆઈ નોંધાયેલ કલા અરજી 390, મોહાડી અને પૌની ક્લસ્ટર",
            "what_it_is": "ભંડારાની અસલી હાથવણાટની તસર સિલ્ક સાડી, જેની કિનારી પર કરવત જેવી ખાસ ડિઝાઇન હોય છે.",
            "how_it_is_made": "મોહાડી અને પૌનીના વણકરો કુદરતી રંગો અને શુદ્ધ તસર રેશમથી પરંપરાગત સાળ પર દિવસો સુધી મહેનત કરીને આ સાડી વણે છે.",
            "why_special": "આ સાડીને સત્તાવાર જીઆઈ ટેગ 390 નું રક્ષણ મળ્યું છે, જે તેની અસલી વિદર્ભ ઓળખની ખાતરી આપે છે.",
        },
        "bn": {
            "craft_name": "ভান্ডারা করবতী কাঠী শাড়ি",
            "district": "ভান্ডারা",
            "gi_info": "জিআই নিবন্ধিত শিল্প আবেদন 390, মোহাদি ও পাউনি ক্লাস্টার",
            "what_it_is": "ভান্ডারার আসল হাতে বোনা তসর সিল্ক শাড়ি, যার পাড়ে করাতের দাঁতের মতো ঐতিহ্যবাহী করবতী নকশা থাকে।",
            "how_it_is_made": "মোহাদি ও পাউনির দক্ষ তাঁতিরা কয়েক দিন ধরে প্রাকৃতিক রং আর খাঁটি তসর রেশম দিয়ে ঐতিহ্যবাহী তাঁতে এটি বোনেন।",
            "why_special": "এই শাড়িটি সরকারি জিআই ট্যাগ 390 দ্বারা সুরক্ষিত, যা বিদর্ভের খাঁটি রেশম ঐতিহ্যের প্রমাণ।",
        },
        "ta": {
            "craft_name": "பண்டாரா கர்வதி காதி புடவை",
            "district": "பண்டாரா",
            "gi_info": "ஜிஐ பதிவு பெற்ற கலை விண்ணப்பம் 390, மோஹாடி மற்றும் பவுனி தொகுப்பு",
            "what_it_is": "பண்டாராவின் அசல் கைத்தறி டசர் பட்டுப் புடவை, இதன் ஓரத்தில் ரம்பம் போன்ற கர்வதி கோவில் பார்டர் இருக்கும்.",
            "how_it_is_made": "மோஹாடி மற்றும் பவுனி நெசவாளர்கள் இயற்கை சாயங்கள் மற்றும் சுத்தமான டசர் பட்டு நூலைப் பயன்படுத்தி பல நாட்கள் கைத்தறியில் நெய்கிறார்கள்.",
            "why_special": "இதற்கு அதிகாரப்பூர்வ ஜிஐ குறியீடு 390 பாதுகாப்பு உள்ளதால் இதன் விதர்பா பாரம்பரிய தரம் உறுதியாகிறது.",
        },
    },
    "Nagpur Handloom": {
        "en": {
            "craft_name": "Nagpur Handloom",
            "district": "Nagpur",
            "gi_info": "Vidarbha Handloom Cluster, Umred and Kamptee",
            "what_it_is": "Pure cotton handloom fabric, sarees, kurtas, and dupattas woven by Nagpur artisan families.",
            "how_it_is_made": "Master weavers in Umred and Kamptee weave each piece slowly on traditional wooden pit-looms using breathable cotton yarn.",
            "why_special": "Unlike machine cloth, handloom fabric stays cool, lasts for years, and keeps traditional weaving alive.",
        },
        "hi": {
            "craft_name": "नागपुर हैंडलूम",
            "district": "नागपुर",
            "gi_info": "विदर्भ हैंडलूम क्लस्टर, उमरेड और कामठी",
            "what_it_is": "नागपुर के बुनकर परिवारों द्वारा शुद्ध सूती धागे से बना हैंडलूम कपड़ा, साड़ी, कुर्ता और दुपट्टा।",
            "how_it_is_made": "उमरेड और कामठी के उस्ताद बुनकर पारंपरिक गड्ढा-करघे पर नरम और हवादार सूती धागे से इसे धीरे-धीरे बुनते हैं।",
            "why_special": "मिल के कपड़े के मुकाबले यह गर्मी में ठंडा रहता है, सालों चलता है और पारंपरिक बुनाई को बचाए रखता है।",
        },
        "mr": {
            "craft_name": "नागपूर हातमाग वस्त्र",
            "district": "नागपूर",
            "gi_info": "विदर्भ हातमाग समूह, उमरेड आणि कामठी",
            "what_it_is": "नागपूरच्या विणकर कुटुंबांनी शुद्ध सुती धाग्यापासून विणलेले हातमागाचे कापड, साड्या, कुर्ते आणि दुपट्टे.",
            "how_it_is_made": "उमरेड आणि कामठीतील निष्णात विणकर पारंपरिक लाकडी मागावर मऊ आणि हवा खेळती राहणाऱ्या सुती धाग्याने हे विणकाम करतात.",
            "why_special": "यंत्रमागापेक्षा हे कापड उन्हाळ्यात थंड राहते, वर्षानुवर्षे टिकते आणि पारंपरिक विणकाम जपते.",
        },
        "gu": {
            "craft_name": "નાગપુર હેન્ડલૂમ",
            "district": "નાગપુર",
            "gi_info": "વિદર્ભ હેન્ડલૂમ ક્લસ્ટર, ઉમરેડ અને કામઠી",
            "what_it_is": "નાગપુરના વણકર પરિવારો દ્વારા શુદ્ધ સુતરાઉ દોરામાંથી વણાયેલું હેન્ડલૂમ કાપડ, સાડી, કુર્તા અને દુપટ્ટા.",
            "how_it_is_made": "ઉમરેડ અને કામઠીના કુશળ વણકરો પરંપરાગત લાકડાની સાળ પર નરમ અને હવાદાર સુતરાઉ દોરાથી ધીરજપૂર્વક આ વણે છે.",
            "why_special": "મિલના કાપડ કરતાં આ ગરમીમાં ઠંડુ રહે છે, વર્ષો સુધી ટકે છે અને પરંપરાગત વણાટ કલાને જીવંત રાખે છે.",
        },
        "bn": {
            "craft_name": "নাগপুর হ্যান্ডলুম",
            "district": "নাগপুর",
            "gi_info": "বিদর্ভ হ্যান্ডলুম ক্লাস্টার, উমরেড ও কাম্পটি",
            "what_it_is": "নাগপুরের তাঁতি পরিবারগুলোর খাঁটি সুতির হাতে বোনা কাপড়, শাড়ি, কুর্তা এবং ওড়না।",
            "how_it_is_made": "উমরেড ও কাম্পটির দক্ষ তাঁতিরা ঐতিহ্যবাহী কাঠের তাঁতে নরম ও আরামদায়ক সুতির সুতো দিয়ে ধীরে ধীরে এটি বোনেন।",
            "why_special": "কলের কাপড়ের চেয়ে এটি গরমে অনেক আরামদায়ক, দীর্ঘস্থায়ী এবং ঐতিহ্যবাহী তাঁতশিল্পকে বাঁচিয়ে রাখে।",
        },
        "ta": {
            "craft_name": "நாக்பூர் கைத்தறி",
            "district": "நாக்பூர்",
            "gi_info": "விதர்பா கைத்தறி தொகுப்பு, உம்ரெட் மற்றும் காம்ப்டீ",
            "what_it_is": "நாக்பூர் நெசவாளர் குடும்பங்கள் சுத்தமான பருத்தி நூலில் நெய்த கைத்தறி துணி, புடவை, குர்தா மற்றும் துப்பட்டாக்கள்.",
            "how_it_is_made": "உம்ரெட் மற்றும் காம்ப்டீ பகுதியில் உள்ள கைத்தறி கலைஞர்கள் பாரம்பரிய மரத் தறியில் மென்மையான பருத்தி நூலால் பொறுமையாக நெய்கிறார்கள்.",
            "why_special": "ஆலைத் துணிகளை விட இது வெயிலில் குளிர்ச்சியாக இருக்கும், பல ஆண்டுகள் உழைக்கும், பாரம்பரிய நெசவையும் காக்கிறது.",
        },
    },
    "Maharashtra Warli Paintings": {
        "en": {
            "craft_name": "Maharashtra Warli Painting",
            "district": "Wardha",
            "gi_info": "GI Registered Tribal Folk Art Application 239",
            "what_it_is": "Traditional Warli tribal folk painting showing village life, harvest dances, and nature.",
            "how_it_is_made": "Artists paint fine geometric figures using natural white rice paste over earthy red or brown backgrounds.",
            "why_special": "Protected under GI Application 239, Warli is one of India's oldest living tribal art traditions.",
        },
        "hi": {
            "craft_name": "महाराष्ट्र वारली पेंटिंग",
            "district": "वर्धा",
            "gi_info": "जीआई पंजीकृत जनजातीय लोक कला आवेदन 239",
            "what_it_is": "पारंपरिक वारली जनजातीय लोक चित्रकला, जिसमें गांव का जीवन, फसल नृत्य और प्रकृति के सुंदर दृश्य होते हैं।",
            "how_it_is_made": "कलाकार मिट्टी के लाल या भूरे रंग की पृष्ठभूमि पर प्राकृतिक सफेद चावल के घोल से बारीक ज्यामितीय आकृतियां बनाते हैं।",
            "why_special": "जीआई टैग 239 से सुरक्षित वारली भारत की सबसे पुरानी जीवित जनजातीय कलाओं में से एक है।",
        },
        "mr": {
            "craft_name": "महाराष्ट्र वारली चित्रकला",
            "district": "वर्धा",
            "gi_info": "जीआय नोंदणीकृत आदिवासी लोककला अर्ज क्रमांक 239",
            "what_it_is": "गावातील जीवन, पीक कापणीचा नाच आणि निसर्गाशी नाते दाखवणारी पारंपरिक वारली आदिवासी चित्रकला.",
            "how_it_is_made": "कलाकार गेरू किंवा मातीच्या पार्श्वभूमीवर तांदळाच्या नैसर्गिक पांढऱ्या पेस्टने सुंदर भौमितिक चित्रे काढतात.",
            "why_special": "जीआय टॅग 239 ने संरक्षित वारली ही भारतातील सर्वात जुन्या जिवंत लोककलांपैकी एक आहे.",
        },
        "gu": {
            "craft_name": "મહારાષ્ટ્ર વારલી ચિત્રકલા",
            "district": "વર્ધા",
            "gi_info": "જીઆઈ નોંધાયેલ આદિવાસી લોકકલા અરજી 239",
            "what_it_is": "ગામડાનું જીવન, લણણીનો ઉત્સવ અને પ્રકૃતિ દર્શાવતી પરંપરાગત વારલી આદિવાસી ચિત્રકલા.",
            "how_it_is_made": "કલાકારો માટીના લાલ કે બદામી રંગ પર ચોખાની કુદરતી સફેદ પેસ્ટથી સુંદર ભૌમિતિક આકૃતિઓ દોરે છે.",
            "why_special": "જીઆઈ ટેગ 239 થી સુરક્ષિત વારલી ભારતની સૌથી જૂની જીવંત આદિવાસી કલાઓમાંની એક છે.",
        },
        "bn": {
            "craft_name": "মহারাষ্ট্র ওয়ারলি চিত্রকলা",
            "district": "ওয়ার্ধা",
            "gi_info": "জিআই নিবন্ধিত উপজাতীয় লোকশিল্প আবেদন 239",
            "what_it_is": "গ্রামের জীবন, ফসল কাটার নাচ ও প্রকৃতির ছবি তুলে ধরা ঐতিহ্যবাহী ওয়ারলি উপজাতীয় লোকচিত্র।",
            "how_it_is_made": "শিল্পীরা মাটির লাল বা বাদামি পটভূমিতে চালের প্রাকৃতিক সাদা পেস্ট দিয়ে সূক্ষ্ম জ্যামিতিক নকশা আঁকেন।",
            "why_special": "জিআই ট্যাগ 239 দ্বারা সুরক্ষিত ওয়ারলি ভারতের প্রাচীনতম জীবন্ত উপজাতীয় শিল্পধারাগুলোর একটি।",
        },
        "ta": {
            "craft_name": "மகாராஷ்டிரா வார்லி ஓவியம்",
            "district": "வர்தா",
            "gi_info": "ஜிஐ பதிவு பெற்ற பழங்குடி நாட்டுப்புறக் கலை விண்ணப்பம் 239",
            "what_it_is": "கிராம வாழ்க்கை, அறுவடை நடனம் மற்றும் இயற்கையை சித்தரிக்கும் பாரம்பரிய வார்லி பழங்குடி ஓவியம்.",
            "how_it_is_made": "கலைஞர்கள் செம்மண் அல்லது பழுப்பு நிற பின்னணியில் அரிசி மாவின் இயற்கை வெள்ளை வண்ணத்தால் நுணுக்கமான வடிவங்களை வரைகிறார்கள்.",
            "why_special": "ஜிஐ குறியீடு 239 பாதுகாப்பு பெற்ற வார்லி இந்தியாவின் மிகப் பழமையான வாழும் பழங்குடி கலைகளில் ஒன்றாகும்.",
        },
    },
    "Nagpur Orange Products": {
        "en": {
            "craft_name": "Nagpur Orange Products",
            "district": "Nagpur",
            "gi_info": "GI Tagged Nagpur Mandarin Orange Application 385, Kalmeshwar and Katol",
            "what_it_is": "GI-tagged Nagpur mandarin oranges and artisanal farm products like marmalade, juice, and natural peel goods.",
            "how_it_is_made": "Harvested from sun-ripened Vidarbha orchards in Kalmeshwar and Katol and prepared in small batches by local growers.",
            "why_special": "Protected under GI Application 385, Nagpur oranges are famous across India for their sweet aroma and rich taste.",
        },
        "hi": {
            "craft_name": "नागपुर संतरा उत्पाद",
            "district": "नागपुर",
            "gi_info": "जीआई टैग नागपुर संतरा आवेदन 385, कलमेश्वर और काटोल",
            "what_it_is": "जीआई टैग वाले ताजे नागपुर संतरे और उनसे बने जैम, जूस तथा प्राकृतिक छिलके के उत्पाद।",
            "how_it_is_made": "कलमेश्वर और काटोल के बागों में धूप में पके संतरों को तोड़कर स्थानीय किसान छोटे बैच में इन्हें तैयार करते हैं।",
            "why_special": "जीआई टैग 385 से प्रमाणित नागपुर संतरा अपनी मीठी खुशबू और अनोखे स्वाद के लिए पूरे देश में मशहूर है।",
        },
        "mr": {
            "craft_name": "नागपूर संत्री उत्पादने",
            "district": "नागपूर",
            "gi_info": "जीआय टॅग नागपूर संत्री अर्ज क्रमांक 385, कळमेश्वर आणि काटोल",
            "what_it_is": "जीआय टॅग असलेली ताजी नागपूर संत्री आणि त्यापासून बनवलेले जॅम, रस आणि नैसर्गिक सालीची उत्पादने.",
            "how_it_is_made": "कळमेश्वर आणि काटोलच्या बागांमधील उन्हात पिकलेल्या संत्र्यांपासून स्थानिक शेतकरी ही उत्पादने घरगुती पद्धतीने बनवतात.",
            "why_special": "जीआय टॅग 385 प्राप्त नागपूर संत्री आपल्या गोड सुगंधासाठी आणि चवीसाठी देशभर प्रसिद्ध आहेत.",
        },
        "gu": {
            "craft_name": "નાગપુર સંતરા ઉત્પાદનો",
            "district": "નાગપુર",
            "gi_info": "જીઆઈ ટેગ નાગપુર સંતરા અરજી 385, કલમેશ્વર અને કાટોલ",
            "what_it_is": "જીઆઈ ટેગ ધરાવતા તાજા નાગપુર સંતરા અને તેમાંથી બનાવેલ જામ, જ્યુસ અને કુદરતી છાલની વસ્તુઓ.",
            "how_it_is_made": "કલમેશ્વર અને કાટોલના બગીચામાંથી સૂર્યપ્રકાશમાં પાકેલા સંતરા તોડીને સ્થાનિક ખેડૂતો નાના બેચમાં આ તૈયાર કરે છે.",
            "why_special": "જીઆઈ ટેગ 385 થી પ્રમાણિત નાગપુર સંતરા તેની મીઠી સુગંધ અને અનોખા સ્વાદ માટે દેશભરમાં જાણીતા છે.",
        },
        "bn": {
            "craft_name": "নাগপুর কমলালেবু পণ্য",
            "district": "নাগপুর",
            "gi_info": "জিআই ট্যাগ নাগপুর কমলালেবু আবেদন 385, কলমেশ্বর ও কাটোল",
            "what_it_is": "জিআই ট্যাগযুক্ত তাজা নাগপুর কমলালেবু এবং তা থেকে তৈরি জ্যাম, রস ও প্রাকৃতিক খোসার পণ্য।",
            "how_it_is_made": "কলমেশ্বর ও কাটোলের বাগানে রোদে পাকা কমলালেবু তুলে স্থানীয় চাষিরা ছোট ব্যাচে যত্ন করে এগুলো তৈরি করেন।",
            "why_special": "জিআই ট্যাগ 385 প্রাপ্ত নাগপুর কমলালেবু তার মিষ্টি সুবাস ও দারুণ স্বাদের জন্য সারা দেশে বিখ্যাত।",
        },
        "ta": {
            "craft_name": "நாக்பூர் ஆரஞ்சு பொருட்கள்",
            "district": "நாக்பூர்",
            "gi_info": "ஜிஐ குறியீடு நாக்பூர் ஆரஞ்சு விண்ணப்பம் 385, கல்மேஸ்வர் மற்றும் கடோல்",
            "what_it_is": "ஜிஐ குறியீடு பெற்ற புதிய நாக்பூர் ஆரஞ்சு பழங்கள் மற்றும் அதிலிருந்து தயாரிக்கப்பட்ட ஜாம், சாறு மற்றும் தோல் பொருட்கள்.",
            "how_it_is_made": "கல்மேஸ்வர் மற்றும் கடோல் தோட்டங்களில் வெயிலில் பழுத்த ஆரஞ்சு பழங்களைப் பறித்து உள்ளூர் விவசாயிகள் சிறிய அளவில் தயாரிக்கிறார்கள்.",
            "why_special": "ஜிஐ குறியீடு 385 அங்கீகாரம் பெற்ற நாக்பூர் ஆரஞ்சு அதன் இனிமையான நறுமணத்திற்கும் சுவைக்கும் நாடு முழுவதும் புகழ்பெற்றது.",
        },
    },
}


def get_localized_craft(craft_type: str, lang: str) -> Dict[str, str]:
    craft_map = CRAFT_LOCALIZED.get(craft_type) or CRAFT_LOCALIZED["Wardha Bamboo Crafts"]
    return craft_map.get(lang) or craft_map["en"]


def _craft_with_origin(craft_name: str, district: str, template: str) -> str:
    if district.lower() in craft_name.lower():
        return craft_name
    return template.format(district=district, craft_name=craft_name)


def build_fluent_reply(
    lang: str,
    intent: str,
    spoken_text: str,
    translated_spoken_en: str,
    translated_spoken_local: str,
    craft_type: str,
    pricing: Dict[str, Any],
) -> Tuple[str, str, Dict[str, str]]:
    """
    Returns (sahayak_answer_local, english_description, product_explain_local)
    using natural, idiomatic, friend-like spoken language for all 6 languages.
    """
    loc = get_localized_craft(craft_type, lang)
    en_loc = get_localized_craft(craft_type, "en")

    trader = int(pricing["trader_payout"])
    direct = int(pricing["recommended_direct_price"])
    online = int(pricing["online_retail_benchmark"])
    uplift = int(round(float(pricing["profit_uplift_pct"])))
    net_payout = int(round(float(pricing["net_artisan_payout"])))
    buyer_saves = int(round(float(pricing["buyer_savings_pct"])))

    craft_name = loc["craft_name"]
    district = loc["district"]
    gi_info = loc["gi_info"]
    what_it_is = loc["what_it_is"]
    how_it_is_made = loc["how_it_is_made"]
    why_special = loc["why_special"]

    craft_origin_en = _craft_with_origin(craft_name, district, "{craft_name} from {district}")
    craft_origin_hi = _craft_with_origin(craft_name, district, "{district} का {craft_name}")
    craft_origin_mr = _craft_with_origin(craft_name, district, "{district} ची {craft_name}")
    craft_origin_gu = _craft_with_origin(craft_name, district, "{district} ની {craft_name}")
    craft_origin_bn = _craft_with_origin(craft_name, district, "{district} জেলার {craft_name}")
    craft_origin_ta = _craft_with_origin(craft_name, district, "{district} பகுதியின் {craft_name}")

    explain_local = {
        "what_it_is": what_it_is,
        "how_it_is_made": how_it_is_made,
        "why_special": why_special,
    }

    clean_en_spoken = (translated_spoken_en or spoken_text).strip().rstrip(".")
    if intent == "description" and clean_en_spoken:
        english_desc = f"{clean_en_spoken}. Authentic {en_loc['craft_name']} from {en_loc['district']} ({en_loc['gi_info']}). {en_loc['what_it_is']}"
    else:
        english_desc = f"Verified {en_loc['craft_name']} from {en_loc['district']}. {en_loc['what_it_is']} {en_loc['how_it_is_made']}"

    clean_local_spoken = (translated_spoken_local or spoken_text).strip().rstrip("।.")

    if lang == "hi":
        if intent == "greeting":
            reply = (
                f"नमस्ते दोस्त! मैं आपका लोकसेतु साथी हूँ और आपकी हर कदम मदद के लिए यहाँ हूँ। "
                f"आपने जो फोटो दिखाई है, वह {craft_origin_hi} है। {what_it_is} "
                f"इसका सही और सीधा दाम {direct} रुपये है, जिससे आपको बिचौलियों से {uplift} प्रतिशत ज्यादा कमाई होती है। "
                f"आप मुझसे कीमत, गुणवत्ता या अपने सामान के बारे में कुछ भी पूछ सकते हैं।"
            )
        elif intent == "pricing":
            reply = (
                f"चलिए, साथ मिलकर इसकी सही कीमत देखते हैं! आपने जो सामान दिखाया है, वह {craft_origin_hi} है। {what_it_is} "
                f"आमतौर पर बिचौलिए इसके लिए सिर्फ {trader} रुपये देते हैं, जो आपकी मेहनत के हिसाब से बिल्कुल सही नहीं है। "
                f"लोकसेतु पर आप इसे आराम से {direct} रुपये में बेच सकते हैं, और खरीदार को भी {online} रुपये के मुकाबले {buyer_saves} प्रतिशत की बचत होती है। "
                f"सिर्फ 7 प्रतिशत शुल्क कटने के बाद, लगभग {net_payout} रुपये सीधे आपके यूपीआई खाते में आएंगे, यानी {uplift} प्रतिशत ज्यादा मुनाफा!"
            )
        elif intent == "authenticity":
            reply = (
                f"जी हाँ, यह सौ प्रतिशत असली और प्रमाणित हस्तशिल्प है! आपने जो सामान अपलोड किया है, वह {craft_origin_hi} है और {gi_info} के तहत आता है। "
                f"{how_it_is_made} {why_special} "
                f"जब आप इसे लोकसेतु पर प्रकाशित करेंगे, तो इसके साथ एक सुरक्षित क्यूआर विरासत पासपोर्ट बन जाएगा, जो हर खरीदार को इसकी असलियत और {direct} रुपये का सही दाम दिखाएगा।"
            )
        elif intent == "payment":
            reply = (
                f"दोस्त, नकली ऑर्डर की चिंता बिल्कुल मत कीजिए, हम आपकी पूरी सुरक्षा करते हैं। "
                f"लोकसेतु पर कैश ऑन डिलीवरी पूरी तरह बंद है, इसलिए खरीदार घर से पिकअप से पहले ही यूपीआई से पूरा भुगतान करते हैं। "
                f"आपके {craft_name} की {direct} रुपये की बिक्री पर, सिर्फ 5 प्रतिशत प्लेटफॉर्म और 2 प्रतिशत यूपीआई शुल्क कटकर, करीब {net_payout} रुपये सीधे आपके खाते में आएंगे।"
            )
        elif intent == "publish":
            reply = (
                f"अपना {craft_name} बेचना बहुत ही आसान है! पहले अपने सामान की जानकारी देख लें, {what_it_is} "
                f"हमारे हिसाब से इसकी सही कीमत {direct} रुपये है, जिसमें आपको करीब {net_payout} रुपये सीधा मिलेगा। "
                f"जब आप तैयार हों, तो प्रकाशित करें और क्यूआर बनाएं बटन दबा दें, या सिर्फ दाम जांचने के लिए ड्राफ्ट सहेजें चुन लें।"
            )
        elif intent == "description":
            reply = (
                f"बहुत बढ़िया, बताने के लिए धन्यवाद! मैंने आपकी बात से खरीदारों के लिए साफ विवरण तैयार कर दिया है। "
                f"आपका सामान {craft_origin_hi} से मेल खाता है। {how_it_is_made} "
                f"बिचौलियों के {trader} रुपये के बजाय इसकी सही कीमत {direct} रुपये है, जिससे आपको करीब {net_payout} रुपये सीधा मिलेगा। "
                f"तैयार होते ही प्रकाशित करें और क्यूआर बनाएं पर क्लिक करें।"
            )
        else:
            prefix = f"आपने पूछा कि {clean_local_spoken}। " if clean_local_spoken else ""
            reply = (
                f"{prefix}चलिए मैं आपको आसानी से समझाता हूँ। आपने जो उत्पाद अपलोड किया है, वह {craft_origin_hi} है। "
                f"{what_it_is} {why_special} "
                f"लोकसेतु पर इसकी सही सीधी कीमत {direct} रुपये है, जबकि बिचौलिए सिर्फ {trader} रुपये देते हैं, यानी आपको {uplift} प्रतिशत ज्यादा लाभ मिलता है।"
            )
        return reply, english_desc, explain_local

    if lang == "mr":
        if intent == "greeting":
            reply = (
                f"नमस्कार मित्रा! मी तुमचा लोकसेतू सोबती आहे आणि प्रत्येक टप्प्यावर मदत करायला तयार आहे. "
                f"तुम्ही दाखवलेली वस्तू {craft_origin_mr} आहे. {what_it_is} "
                f"तिची योग्य थेट किंमत {direct} रुपये आहे, ज्यामुळे दलालांपेक्षा तुम्हाला {uplift} टक्के जास्त नफा मिळतो. "
                f"किंमतीबद्दल, दर्जाबद्दल किंवा तुमच्या वस्तूबद्दल काहीही मोकळेपणाने विचारा."
            )
        elif intent == "pricing":
            reply = (
                f"चला, आपण एकत्र या वस्तूची योग्य किंमत पाहूया! तुम्ही दाखवलेली वस्तू {craft_origin_mr} आहे. {what_it_is} "
                f"साधारणपणे दलाल याला फक्त {trader} रुपये देतात, जे तुमच्या मेहनतीच्या मानाने अजिबात योग्य नाही. "
                f"लोकसेतूवर याची योग्य किंमत {direct} रुपये आहे, आणि तरीही खरेदीदारांना {online} रुपयांच्या तुलनेत {buyer_saves} टक्के बचत होते. "
                f"फक्त 7 टक्के शुल्क वजा होऊन, साधारण {net_payout} रुपये थेट तुमच्या युपीआय खात्यात येतील, म्हणजे तब्बल {uplift} टक्के जास्त कमाई!"
            )
        elif intent == "authenticity":
            reply = (
                f"हो मित्रा, ही शंभर टक्के अस्सल आणि प्रमाणित कलाकृती आहे! तुम्ही अपलोड केलेली वस्तू {craft_origin_mr} असून ती {gi_info} अंतर्गत येते. "
                f"{how_it_is_made} {why_special} "
                f"तुम्ही ही वस्तू प्रकाशित करताच तिला सुरक्षित क्यूआर वारसा पासपोर्ट मिळतो, ज्यामुळे खरेदीदारांना अस्सलपणा आणि {direct} रुपये योग्य दराची खात्री पटते."
            )
        elif intent == "payment":
            reply = (
                f"बनावट ऑर्डरची अजिबात काळजी करू नका, आपण पूर्ण सुरक्षित व्यवस्था ठेवली आहे. "
                f"लोकसेतूवर कॅश ऑन डिलिव्हरी पूर्णपणे बंद आहे, त्यामुळे खरेदीदार आधीच युपीआयद्वारे पैसे भरतात आणि नंतर घरपोच पिकअप होते. "
                f"तुमच्या {direct} रुपयांच्या {craft_name} विक्रीतून फक्त 5 टक्के प्लॅटफॉर्म आणि 2 टक्के युपीआय शुल्क वजा जाऊन सुमारे {net_payout} रुपये थेट तुम्हाला मिळतात."
            )
        elif intent == "publish":
            reply = (
                f"तुमची {craft_name} विकायला टाकणे अगदी सोपे आहे! आधी तुमच्या वस्तूची माहिती तपासा, {what_it_is} "
                f"याची योग्य किंमत {direct} रुपये ठरली असून तुम्हाला सुमारे {net_payout} रुपये थेट हातात मिळतील. "
                f"तयार असाल तेव्हा प्रकाशित करा आणि क्यूआर बनवा दाबा, किंवा फक्त दर तपासण्यासाठी ड्राफ्ट जतन करा निवडा."
            )
        elif intent == "description":
            reply = (
                f"छान, माहिती सांगितल्याबद्दल धन्यवाद! मी तुमच्या शब्दांवरून खरेदीदारांसाठी छान इंग्रजी वर्णन तयार केले आहे. "
                f"तुमची वस्तू {craft_origin_mr} शी जुळते. {how_it_is_made} "
                f"दलालांकडून मिळणाऱ्या {trader} रुपयांऐवजी याची योग्य किंमत {direct} रुपये आहे, म्हणजे सुमारे {net_payout} रुपये थेट तुमच्या खात्यात येतील. "
                f"तयार होताच प्रकाशित करा आणि क्यूआर बनवा वर क्लिक करा."
            )
        else:
            prefix = f"तुम्ही विचारले की {clean_local_spoken}. " if clean_local_spoken else ""
            reply = (
                f"{prefix}मी सोप्या शब्दांत समजावून सांगतो. तुम्ही अपलोड केलेली वस्तू {craft_origin_mr} आहे. "
                f"{what_it_is} {why_special} "
                f"लोकसेतूवर याची योग्य थेट किंमत {direct} रुपये आहे, तर दलाल फक्त {trader} रुपये देतात, म्हणजे तुम्हाला {uplift} टक्के जास्त फायदा होतो."
            )
        return reply, english_desc, explain_local

    if lang == "gu":
        if intent == "greeting":
            reply = (
                f"નમસ્તે મિત્ર! હું તમારો લોકસેતુ સાથી છું અને તમને દરેક પગલે મદદ કરવા તૈયાર છું. "
                f"તમે બતાવેલો ફોટો {craft_origin_gu} નો છે. {what_it_is} "
                f"આની યોગ્ય સીધી કિંમત {direct} રૂપિયા છે, જેનાથી તમને વચેટિયા કરતાં {uplift} ટકા વધુ કમાણી થાય છે. "
                f"તમે કિંમત, ગુણવત્તા કે તમારી વસ્તુ વિશે કંઈ પણ પૂછી શકો છો."
            )
        elif intent == "pricing":
            reply = (
                f"ચાલો, આપણે સાથે મળીને આની યોગ્ય કિંમત જોઈએ! તમે અપલોડ કરેલી વસ્તુ {craft_origin_gu} છે. {what_it_is} "
                f"સામાન્ય રીતે વચેટિયા આના ફક્ત {trader} રૂપિયા આપે છે, જે તમારી મહેનત સામે બિલકુલ યોગ્ય નથી. "
                f"લોકસેતુ પર આની યોગ્ય કિંમત {direct} રૂપિયા છે, અને ગ્રાહકોને પણ {online} રૂપિયાની સામે {buyer_saves} ટકા બચત થાય છે. "
                f"ફક્ત 7 ટકા ફી બાદ કરતાં, લગભગ {net_payout} રૂપિયા સીધા તમારા યુપીઆઈ ખાતામાં આવશે, એટલે {uplift} ટકા વધુ નફો!"
            )
        elif intent == "authenticity":
            reply = (
                f"હા મિત્ર, આ સો ટકા અસલી અને પ્રમાણિત હસ્તકલા છે! તમે અપલોડ કરેલી વસ્તુ {craft_origin_gu} છે અને {gi_info} હેઠળ આવે છે. "
                f"{how_it_is_made} {why_special} "
                f"તમે આને પ્રકાશિત કરશો એટલે સુરક્ષિત ક્યુઆર વારસા પાસપોર્ટ બની જશે, જે ગ્રાહકોને તેની અસલિયત અને {direct} રૂપિયાની યોગ્ય કિંમતની ખાતરી આપશે."
            )
        elif intent == "payment":
            reply = (
                f"નકલી ઓર્ડરની બિલકુલ ચિંતા ન કરશો, અહીં તમારી પૂરી સુરક્ષા છે. "
                f"લોકસેતુ પર કેશ ઓન ડિલિવરી બંધ છે, એટલે ખરીદદાર ઘરેથી પિકઅપ પહેલાં જ યુપીઆઈ થી પૈસા ચૂકવે છે. "
                f"તમારી {craft_name} ના {direct} રૂપિયાના વેચાણ પર ફક્ત 5 ટકા પ્લેટફોર્મ અને 2 ટકા યુપીઆઈ ફી બાદ થઈને લગભગ {net_payout} રૂપિયા સીધા તમને મળશે."
            )
        elif intent == "publish":
            reply = (
                f"તમારી {craft_name} વેચાણ માટે મૂકવી ખૂબ જ સરળ છે! પહેલાં તમારી વસ્તુની વિગત તપાસો, {what_it_is} "
                f"અમારી ગણતરી મુજબ આની યોગ્ય કિંમત {direct} રૂપિયા છે અને તમને લગભગ {net_payout} રૂપિયા સીધા મળશે. "
                f"તૈયાર હોવ ત્યારે પ્રકાશિત કરો અને ક્યુઆર બનાવો દબાવો, અથવા ફક્ત ભાવ જોવા માટે ડ્રાફ્ટ સાચવો પસંદ કરો."
            )
        elif intent == "description":
            reply = (
                f"ખૂબ સરસ, વિગત જણાવવા બદલ આભાર! મેં તમારી વાત પરથી ગ્રાહકો માટે સ્પષ્ટ અંગ્રેજી વર્ણન તૈયાર કરી દીધું છે. "
                f"તમારી વસ્તુ {craft_origin_gu} સાથે મેળ ખાય છે. {how_it_is_made} "
                f"વચેટિયાના {trader} રૂપિયાને બદલે આની યોગ્ય કિંમત {direct} રૂપિયા છે, એટલે લગભગ {net_payout} રૂપિયા સીધા તમારા હાથમાં આવશે. "
                f"તૈયાર હોવ એટલે પ્રકાશિત કરો અને ક્યુઆર બનાવો પર ક્લિક કરો."
            )
        else:
            prefix = f"તમે પૂછ્યું કે {clean_local_spoken}. " if clean_local_spoken else ""
            reply = (
                f"{prefix}ચાલો હું સરળ રીતે સમજાવું. તમે અપલોડ કરેલી વસ્તુ {craft_origin_gu} છે. "
                f"{what_it_is} {why_special} "
                f"લોકસેતુ પર આની યોગ્ય સીધી કિંમત {direct} રૂપિયા છે, જ્યારે વચેટિયા ફક્ત {trader} રૂપિયા આપે છે, એટલે તમને {uplift} ટકા વધુ ફાયદો થાય છે."
            )
        return reply, english_desc, explain_local

    if lang == "bn":
        if intent == "greeting":
            reply = (
                f"নমস্কার বন্ধু! আমি আপনার লোকসেতু সঙ্গী, প্রতিটি ধাপে আপনাকে সাহায্য করতে এখানে আছি। "
                f"আপনার দেখানো ছবিটি {craft_origin_bn}। {what_it_is} "
                f"এর ন্যায্য সরাসরি দাম {direct} টাকা, যাতে মধ্যস্বত্বভোগীর চেয়ে আপনার {uplift} শতাংশ বেশি লাভ হয়। "
                f"দাম, মান বা আপনার পণ্য সম্পর্কে যা খুশি আমাকে জিজ্ঞাসা করতে পারেন।"
            )
        elif intent == "pricing":
            reply = (
                f"চলুন, একসাথে এর ন্যায্য দাম দেখে নিই! আপনি যে পণ্যটি দিয়েছেন, সেটি {craft_origin_bn}। {what_it_is} "
                f"সাধারণত ফড়েরা এর জন্য মাত্র {trader} টাকা দেয়, যা আপনার পরিশ্রমের তুলনায় একদমই ন্যায্য নয়। "
                f"লোকসেতুতে এর সঠিক দাম {direct} টাকা, আর ক্রেতারাও {online} টাকার তুলনায় {buyer_saves} শতাংশ সাশ্রয় পান। "
                f"মাত্র 7 শতাংশ ফি বাদ দিয়ে প্রায় {net_payout} টাকা সরাসরি আপনার ইউপিআই অ্যাকাউন্টে আসবে, মানে {uplift} শতাংশ বেশি আয়!"
            )
        elif intent == "authenticity":
            reply = (
                f"হ্যাঁ বন্ধু, এটি একশ শতাংশ খাঁটি এবং আসল হস্তশিল্প! আপনি যে পণ্যটি আপলোড করেছেন, তা {craft_origin_bn} এবং {gi_info}-এর অন্তর্ভুক্ত। "
                f"{how_it_is_made} {why_special} "
                f"আপনি এটি প্রকাশ করলেই একটি সুরক্ষিত কিউআর হেরিটেজ পাসপোর্ট তৈরি হবে, যা ক্রেতাদের কাছে এর আসল পরিচয় আর {direct} টাকার ন্যায্য মূল্য নিশ্চিত করবে।"
            )
        elif intent == "payment":
            reply = (
                f"ভুয়া অর্ডার নিয়ে একদম চিন্তা করবেন না বন্ধু, এখানে আপনার সম্পূর্ণ সুরক্ষা রয়েছে। "
                f"লোকসেতুতে ক্যাশ অন ডেলিভারি পুরোপুরি বন্ধ, তাই ক্রেতারা ডোরস্টেপ পিকআপের আগেই ইউপিআই-এর মাধ্যমে টাকা পরিশোধ করেন। "
                f"আপনার {direct} টাকার {craft_name} বিক্রিতে মাত্র 5 শতাংশ প্ল্যাটফর্ম ও 2 শতাংশ ইউপিআই ফি বাদে প্রায় {net_payout} টাকা সরাসরি আপনার অ্যাকাউন্টে যাবে।"
            )
        elif intent == "publish":
            reply = (
                f"আপনার {craft_name} বিক্রির জন্য তালিকাভুক্ত করা খুবই সহজ! প্রথমে আপনার পণ্যের বিবরণ দেখে নিন, {what_it_is} "
                f"এর ন্যায্য দাম {direct} টাকা, আর আপনি সরাসরি হাতে পাবেন প্রায় {net_payout} টাকা। "
                f"প্রস্তুত হলে প্রকাশ করুন ও কিউআর তৈরি করুন বোতামে চাপ দিন, অথবা শুধু দাম যাচাই করতে ড্রাফট সংরক্ষণ করুন।"
            )
        elif intent == "description":
            reply = (
                f"দারুণ, তথ্য দেওয়ার জন্য ধন্যবাদ! আপনার কথা থেকে আমি ক্রেতাদের জন্য সুন্দর ইংরেজি বিবরণ তৈরি করে নিয়েছি। "
                f"আপনার পণ্যটি {craft_origin_bn}-এর সাথে মিলে যায়। {how_it_is_made} "
                f"ফড়েদের {trader} টাকার বদলে এর ন্যায্য দাম {direct} টাকা, যাতে প্রায় {net_payout} টাকা সরাসরি আপনার হাতে আসে। "
                f"প্রস্তুত হলেই প্রকাশ করুন ও কিউআর তৈরি করুন ক্লিক করুন।"
            )
        else:
            prefix = f"আপনি জানতে চেয়েছেন, {clean_local_spoken}। " if clean_local_spoken else ""
            reply = (
                f"{prefix}আমি সহজভাবে বুঝিয়ে বলছি। আপনি যে পণ্যটি আপলোড করেছেন, সেটি {craft_origin_bn}। "
                f"{what_it_is} {why_special} "
                f"লোকসেতুতে এর ন্যায্য সরাসরি দাম {direct} টাকা, যেখানে ফড়েরা দেয় মাত্র {trader} টাকা, অর্থাৎ আপনার {uplift} শতাংশ বেশি লাভ হয়।"
            )
        return reply, english_desc, explain_local

    if lang == "ta":
        if intent == "greeting":
            reply = (
                f"வணக்கம் நண்பா! நான் உங்கள் லோக்ஸேது நண்பன், ஒவ்வொரு கட்டத்திலும் உங்களுக்கு உதவ இங்கே இருக்கிறேன். "
                f"நீங்கள் காட்டிய படம் {craft_origin_ta} ஆகும். {what_it_is} "
                f"இதன் நியாயமான நேரடி விலை {direct} ரூபாய், இதனால் இடைத்தரகர்களை விட உங்களுக்கு {uplift} சதவீதம் கூடுதல் லாபம் கிடைக்கும். "
                f"விலை, தரம் அல்லது உங்கள் பொருளைப் பற்றி எதை வேண்டுமானாலும் கேளுங்கள்."
            )
        elif intent == "pricing":
            reply = (
                f"வாருங்கள், இதன் நியாயமான விலையைச் சேர்ந்து பார்க்கலாம்! நீங்கள் பதிவேற்றிய பொருள் {craft_origin_ta} ஆகும். {what_it_is} "
                f"வழக்கமாக இடைத்தரகர்கள் இதற்கு {trader} ரூபாய் மட்டுமே தருகிறார்கள், அது உங்கள் கடின உழைப்பிற்குப் போதாது. "
                f"லோக்ஸேதுவில் இதன் நியாயமான விலை {direct} ரூபாய், மேலும் வாங்குபவர்களுக்கும் {online} ரூபாய் ஆன்லைன் விலையை விட {buyer_saves} சதவீதம் மிச்சமாகும். "
                f"சிறிய 7 சதவீத கட்டணம் போக, சுமார் {net_payout} ரூபாய் நேரடியாக உங்கள் யுபிஐ கணக்கிற்கு வரும், அதாவது {uplift} சதவீதம் அதிக வருமானம்!"
            )
        elif intent == "authenticity":
            reply = (
                f"ஆமாம் நண்பா, இது நூறு சதவீதம் அசல் கைவினைப் பொருள்! நீங்கள் பதிவேற்றிய பொருள் {craft_origin_ta} மற்றும் {gi_info} கீழ் வருகிறது. "
                f"{how_it_is_made} {why_special} "
                f"இதை வெளியிட்டவுடன் பாதுகாப்பான கியூஆர் பாரம்பரிய பாஸ்போர்ட் உருவாகும், அது வாங்குபவர்களுக்கு அசல் தரத்தையும் {direct} ரூபாய் நியாய விலையையும் உறுதி செய்யும்."
            )
        elif intent == "payment":
            reply = (
                f"போலி ஆர்டர்களைப் பற்றி கவலைப்படாதீர்கள் நண்பா, இங்கே உங்களுக்கு முழு பாதுகாப்பு உள்ளது. "
                f"லோக்ஸேதுவில் கேஷ் ஆன் டெலிவரி முற்றிலும் நிறுத்தப்பட்டுள்ளது, எனவே வாங்குபவர்கள் பொருளை எடுப்பதற்கு முன்பே யுபிஐ மூலம் பணம் செலுத்துவார்கள். "
                f"உங்கள் {direct} ரூபாய் {craft_name} விற்பனையில் 5 சதவீத தளம் மற்றும் 2 சதவீத யுபிஐ கட்டணம் போக, சுமார் {net_payout} ரூபாய் நேரடியாக உங்கள் கணக்கிற்கு வரும்."
            )
        elif intent == "publish":
            reply = (
                f"உங்கள் {craft_name} பொருளை விற்பனைக்குப் பதிவேற்றுவது மிகவும் எளிது! முதலில் உங்கள் பொருளின் விவரத்தைச் சரிபாருங்கள், {what_it_is} "
                f"இதன் நியாய விலை {direct} ரூபாய், அதில் உங்களுக்கு நேரடியாக சுமார் {net_payout} ரூபாய் கிடைக்கும். "
                f"தயாரானதும் வெளியிட்டு கியூஆர் உருவாக்கு என்பதை அழுத்துங்கள், அல்லது விலையை மட்டும் பார்க்க வரைவாகச் சேமி என்பதைத் தேர்ந்தெடுங்கள்."
            )
        elif intent == "description":
            reply = (
                f"அருமை, விவரம் சொன்னதற்கு நன்றி! நீங்கள் சொன்னதை வைத்து வாங்குபவர்களுக்கான தெளிவான ஆங்கில விளக்கத்தைத் தயார் செய்துவிட்டேன். "
                f"உங்கள் பொருள் {craft_origin_ta} உடன் பொருந்துகிறது. {how_it_is_made} "
                f"இடைத்தரகர்கள் தரும் {trader} ரூபாய்க்கு பதிலாக இதன் நியாய விலை {direct} ரூபாய், எனவே சுமார் {net_payout} ரூபாய் நேரடியாக உங்களுக்குக் கிடைக்கும். "
                f"தயாரானதும் வெளியிட்டு கியூஆர் உருவாக்கு என்பதைக் கிளிக் செய்யுங்கள்."
            )
        else:
            prefix = f"நீங்கள் கேட்டது, {clean_local_spoken}. " if clean_local_spoken else ""
            reply = (
                f"{prefix}நான் எளிமையாக விளக்குகிறேன். நீங்கள் பதிவேற்றிய பொருள் {craft_origin_ta} ஆகும். "
                f"{what_it_is} {why_special} "
                f"லோக்ஸேதுவில் இதன் நியாயமான நேரடி விலை {direct} ரூபாய், ஆனால் இடைத்தரகர்கள் {trader} ரூபாய் மட்டுமே தருகிறார்கள், அதாவது உங்களுக்கு {uplift} சதவீதம் அதிக லாபம்."
            )
        return reply, english_desc, explain_local

    # English (en)
    if intent == "greeting":
        reply = (
            f"Hey! Great to have you here. I am your LokSetu friend, ready to help you step by step. "
            f"Looking at your photo, this is {craft_origin_en}. {what_it_is} {how_it_is_made} "
            f"A fair direct price for this is {direct} rupees, which gets you {uplift} percent more earnings than going through a middleman. "
            f"Just ask me anything about the price, quality, or tell me about your item in your own words!"
        )
    elif intent == "pricing":
        reply = (
            f"Okay, let's check the price together! Your uploaded piece is {craft_origin_en}. {what_it_is} "
            f"Usually middlemen only offer around {trader} rupees for it, which honestly isn't fair for all your hard work. "
            f"Here on LokSetu, a fair price is {direct} rupees, and buyers still save {buyer_saves} percent compared to the {online} rupee online price. "
            f"After a small 7 percent platform and payment fee, about {net_payout} rupees comes straight to your UPI — that's {uplift} percent more money in your pocket!"
        )
    elif intent == "authenticity":
        reply = (
            f"Oh yes, this is completely authentic! Let me tell you a bit about the item you're uploading. "
            f"It is {craft_origin_en}, recognized under {gi_info}. "
            f"{how_it_is_made} {why_special} "
            f"When you publish it here, we create a secure QR Heritage Passport so every buyer knows it's genuinely handmade and priced fairly at {direct} rupees."
        )
    elif intent == "payment":
        reply = (
            f"Don't worry about fake orders at all, friend — we've got you covered! "
            f"Cash on Delivery is completely turned off here, so buyers always pay upfront via UPI before doorstep pickup. "
            f"For your {craft_name} at {direct} rupees, after a tiny 5 percent platform fee and 2 percent UPI fee, about {net_payout} rupees goes straight into your UPI account."
        )
    elif intent == "publish":
        reply = (
            f"Putting your {craft_name} up for sale is super easy! "
            f"First, check your uploaded item details: {what_it_is} "
            f"Our fair price for it is {direct} rupees, so you'll take home about {net_payout} rupees directly. "
            f"Just hit Publish and Generate QR when you're ready to go live, or click Save as Draft if you only wanted to check the rate."
        )
    elif intent == "description":
        reply = (
            f"Got it, thanks for sharing! I turned what you told me into a clean English listing for buyers: {clean_en_spoken}. "
            f"Your uploaded craft matches {craft_origin_en}. {how_it_is_made} "
            f"A fair price for it is {direct} rupees instead of {trader} rupees from middlemen, so you keep about {net_payout} rupees directly. "
            f"Tap Publish and Generate QR whenever you're ready!"
        )
    else:
        prefix = f"Hey, happy to help with that! About {clean_en_spoken}, " if clean_en_spoken else "Hey! "
        reply = (
            f"{prefix}let's look at your uploaded craft together. "
            f"This is {craft_origin_en}. {what_it_is} {why_special} "
            f"A fair price for your work is {direct} rupees compared to {trader} rupees from middlemen, giving you {uplift} percent more profit."
        )

    return reply, english_desc, explain_local


RUPEE_WORD_BY_LANG = {
    "en": "rupees",
    "hi": "रुपये",
    "mr": "रुपये",
    "gu": "રૂપિયા",
    "bn": "টাকা",
    "ta": "ரூபாய்",
}

PERCENT_WORD_BY_LANG = {
    "en": "percent",
    "hi": "प्रतिशत",
    "mr": "टक्के",
    "gu": "ટકા",
    "bn": "শতাংশ",
    "ta": "சதவீதம்",
}


def prepare_text_for_tts(text: str, raw_lang: str) -> str:
    """Clean symbols, dashes, emojis, and acronyms so TTS speaks fluently in every language."""
    lang = (raw_lang or "en").lower().split("-")[0]
    rupee_word = RUPEE_WORD_BY_LANG.get(lang, "rupees")
    pct_word = PERCENT_WORD_BY_LANG.get(lang, "percent")

    out = (text or "").strip()
    # Remove emojis / decorative icons
    out = re.sub(r"[\U00010000-\U0010ffff\u2600-\u27bf]", "", out)
    # Pause cleanly on dashes / pipes / parentheses
    out = re.sub(r"\s*[—–|]+\s*", ", ", out)
    out = out.replace("(", ", ").replace(")", ", ")
    # Expand currency and percentage symbols into native spoken words
    out = re.sub(r"₹\s*([\d,]+(?:\.\d+)?)", rf"\1 {rupee_word}", out)
    out = re.sub(r"(\d+(?:\.\d+)?)\s*%", rf"\1 {pct_word}", out)
    if lang == "en":
        out = re.sub(r"\bUPI\b", "U P I", out)
        out = re.sub(r"\bQR\b", "Q R", out)
        out = re.sub(r"\bGI\b", "G I", out)
    out = re.sub(r"\s+", " ", out).replace(", ,", ",").strip()
    return out
