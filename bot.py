import asyncio
import logging
import os
import random
from aiohttp import web
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import CommandStart
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

BOT_TOKEN = os.getenv("BOT_TOKEN", "9188144940:AAGKGdPCP_X7RJvlPpXk1TBhinPfJuzdX9g")

logging.basicConfig(level=logging.INFO)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

class NameState(StatesGroup):
    waiting_for_name = State()

BAZA = {
    "ona_bday": [
        "💐 Jannatim Onajonim {name}, tug'ilgan kuningiz muborak bo'lsin! Baxtimizga doimo sog'-salomat bo'ling. Yuzingizdan tabassum, qalbingizdan xotirjamlik hech qachon arimasin. Sizning duolaringiz bizning eng katta boyligimiz!",
        "🎂 Mehribonim Onam {name}, tavallud ayyomingiz qutlug' bo'lsin! Bizni voyaga yetkazishda chekkan mashaqqatlaringiz rohatini ko'rib, uzoq yillar davr-u davron suring. Sizni cheksiz yaxshi ko'ramiz!",
        "🌸 Dunyodagi eng aziz insonim — Onajonim {name}! Tug'ilgan kuningiz bilan tabriklayman. Alloh sizga mustahkam sog'lik, uzoq umr va ikki dunyo saodatini ato etsin!",
        "🌷 Qalbi quyoshim Onajonim {name}, tavallud kuningiz muborak! Har bir bosgan qadamingizga gullar unsin, yuzingizdan nur, uyingizdan baraka hech qachon arimasin!"
    ],
    "ona_sher": [
        "🌸 Dunyo tashvishlarin ortmoqlab olgan,\nFarzandim deya o'zini unutib qo'ygan.\nTunlari uxlamay allalar aytgan,\nJannatim Onamni asragin, Alloh!\n\nBaxtimizga sog' bo'ling, {name}!",
        "🌷 Oq oralab qolibdi qora sochingizga,\nAjinlar tushibdi guldek yuzingizga.\nBir umr qarzdorman mehringiz uchun,\nJannatlar poyandoz bo'lsin izingizga!",
        "❤️ Oyog'ingiz ostida jannatlar bor Onajon,\nSiz borsizki, biz uchun charog'on bu keng jahon.\nDuoingiz asraydi har balo-yu qazodan,\nBaxtimizga sog' bo'ling, mehribonim {name}!",
        "💐 Mehringiz oldida quyosh ham xira,\nSizdek zot topilmas jahonda sira.\nUmringiz uzoq bo'lsin, jannatim Onam,\nKo'zingiz ko'rmasin g'am-alam sira!"
    ],
    "ona_dilnoma": [
        "💌 <b>Mehribonim Onajonimga dilnoma...</b>\n\nAzizim {name}, ba'zan kundalik tashvishlar bilan bo'lib sizga qanchalik minnatdor ekanimni aytolmay qolaman. Sizning bir og'iz iliq so'zingiz, mehrli nigohingiz menga butun dunyoga teng kuch beradi. Baxtimizga doimo omon bo'ling, Onajon!",
        "🕊️ <b>Qalbim quyoshi — Onamga...</b>\n\nQadrdonim {name}, hayotimdagi har bir yutug'im ortida sizning bedor tunlaringiz va duolaringiz turibdi. Alloh sizdan rozi bo'lsin, umringiz uzoq bo'lsin!",
        "🌸 <b>Yuragim tubidagi rahmat...</b>\n\nOnajonim {name}, agar butun umr xizmatingizda bo'lsam ham, bir kechalik bedorligingiz haqqini ado etolmayman. Sizni dunyolarga alishmayman, mehribonim!"
    ],
    "ota_bday": [
        "👑 Tog'dek tayanchim Otajonim {name}, tug'ilgan kuningiz muborak bo'lsin! Siz borligingiz uchun ko'nglimiz xotirjam, boshimiz baland. Umringiz uzoq, taningiz sog' bo'lsin!",
        "🎂 Qadrli Otam {name}, tavallud ayyomingiz qutlug' bo'lsin! Xonadonimizning fayzi, ustuni va faxri bo'lib uzoq yillar baxtimizga omon bo'ling!",
        "🛡️ Mening eng buyuk ustozim va suyanchim — Otajonim {name}! Tug'ilgan kuningiz bilan tabriklayman. Alloh sizga mustahkam sog'lik, kuch-quvvat va rohat-farog'at bersin!"
    ],
    "ota_sher": [
        "👑 Tog'dek viqoringiz boshimga soya,\nSizning har so'zingiz menga himoya.\nHayot yo'llarida suyanchim o'zingiz,\nBaxtimizga sog' bo'ling, aziz {name}!",
        "🌟 Qadoq qo'llaringiz mehrga to'la,\nSiz uchun qilayin har tongda duo.\nUmringiz uzoq bo'lsin, qadrli Otam,\nBaxtimizga asrasin sizni Xudo!",
        "🛡️ Otam bor — boshimda oltin tojim bor,\nHar qanday sinovga mard ilojim bor.\nSuyangan tog'imsiz, qiblagohimsiz,\nSiz borsiz, hayotda baxt-u taxtim bor!"
    ],
    "ota_dilnoma": [
        "📜 <b>Suyanchim Otajonimga dilnoma...</b>\n\nAziz Otam {name}, hayotda to'g'ri yo'l topishimda, mard va halol bo'lishimda sizning o'gitlaringiz eng katta maktab bo'ldi. Boshimizga doimo soya-salqin bo'lib yuring, Otajon!",
        "🤝 <b>Mening qahramonim — Otamga...</b>\n\nQadrli {name}, bolaligimdan sizga o'xshashni orzu qilganman. Sizning sabringiz, halolligingiz va oilamizga bo'lgan g'amxo'rligingiz oldida bosh egaman!"
    ],
    "buvi_bday": [
        "👵👴 Xonadonimizning fayzi, nuroniy {name}, tug'ilgan kuningiz muborak bo'lsin! Sizning duolaringiz bilan xonadonimiz obod, ishlarimiz barorida. Umringiz bundan-da uzoq bo'lsin!",
        "🎂 Mehribonim {name}, tavallud ayyomingiz qutlug' bo'lsin! Nabira-chevaralaringiz ardog'ida, mustahkam sog'lik bilan yuz yoshlarga kirishingizni tilayman!",
        "💐 Shirin so'zli, duogo'y {name}, tug'ilgan kuningiz bilan tabriklayman! Baxtimizga doimo sog'-salomat bo'ling, qalbingiz hech qachon g'am ko'rmasin!"
    ],
    "buvi_sher": [
        "🌸 Duolari asrar har balolardan,\nHikmatlar yog'ilar aytgan so'zidan.\nXonadonimizning fayz-u barakasi,\nBaxtimizga sog' bo'ling, aziz {name}!",
        "👑 Yuzingizda nur bor, qalbingizda mehr,\nHar bir o'gitingiz hayotiy sehr.\nNabiralar baxtiga omon bo'ling siz,\nUzoq umr ko'ring, qadrli {name}!"
    ],
    "buvi_dilnoma": [
        "💌 <b>Duogo'yim {name}ga dilnoma...</b>\n\nAzizim {name}, bolaligimdagi eng shirin xotiralarim sizning mehringiz va ertaklaringiz bilan bog'liq. Bizning baxtimizga doimo sog'-salomat bo'lib yuring!",
        "🕊️ <b>Xonadonimiz farishtasiga...</b>\n\nQadrli {name}, sizning har bir duoingiz bizga qanot bag'ishlaydi. Alloh sizga xotirjam keksalik va mustahkam sog'lik ato etsin!"
    ],
        "opa_bday": [
        "🌷 Mehribonim Opajonim {name}, tug'ilgan kuningiz muborak bo'lsin! Onamdan keyingi eng yaqin maslahatchim, sirdoshim va mehribonim o'zingizsiz. Baxtingiz butun, umringiz uzoq bo'lsin!",
        "🎂 Go'zalim Opam {name}, tavallud ayyomingiz bilan chin dildan tabriklayman! Yuzingizdan tabassum, xonadoningizdan baraka hech qachon arimasin!",
        "💐 Qadrdonim Opajon {name}, tug'ilgan kuningiz qutlug' bo'lsin! Oilangiz bilan doimo baxtiyor bo'ling, barcha ezgu orzularingiz ro'yobga chiqsin!"
    ],
    "opa_sher": [
        "🌸 Onamning mehrini eslatib turgan,\nHar damda holimni so'rab, qayg'urgan.\nDunyoda eng yaqin sirdoshim o'zing,\nBaxtimga sog' bo'lgin, mehribon Opam, {name}!",
        "💐 Guldek ochilib yur, aziz Opajon,\nSenga yarashadi kulgu va quvonch.\nBaxtingga ko'z tegmasin sira hech qachon,\nSen mening qalbimda eng ulug' ishonch!",
        "🌷 Dardlashsam dardimni olguvchi o'zing,\nBaxtli kunlarimda quvonguvchi o'zing.\nAllohim asrasin seni har doim,\nMehribon, qadrdon, jonajon {name}!"
    ],
    "opa_dilnoma": [
        "💌 <b>Qadrdonim Opajonimga...</b>\n\nAziz Opam {name}, hayotimda sizdek mehribon, tushunadigan va har doim qo'llab-quvvatlaydigan opam borligidan faxrlanaman. Alloh baxt-u saodatingizni ziyoda qilsin!",
        "🌸 <b>Eng yaqin sirdoshimga dilnoma...</b>\n\nMehribonim {name}, qiyin damlarda menga bergan maslahatlaringiz va daldangizni hech qachon unutmayman. Baxtimga doimo omon bo'ling!"
    ],
    "singil_bday": [
        "🎀 Erkatoyim, go'zal Singlim {name}, tug'ilgan kuning muborak bo'lsin! Hayoting bahor gullaridek chiroyli, orzularing esa osmondek beg'ubor bo'lsin. Doimo baxtli bo'l!",
        "🎂 Shirin Singiljonim {name}, tavallud ayyoming qutlug' bo'lsin! Yuzingdan kulgu, qalbingdan quvonch hech qachon arimasin. Baxting hamisha kulib boqsin!",
        "🌸 Beg'uborim Singlim {name}, tug'ilgan kuning bilan! Dunyodagi eng go'zal baxt, omad va quvonchlar senga yor bo'lsin, azizim!"
    ],
    "singil_sher": [
        "🌷 Uyimizning guli, erka singiljon,\nKulgingdan yorishar bu keng jahon.\nBaxting butun bo'lsin, omading kulsin,\nOmon bo'l, baxtli bo'l har dam, har qachon, {name}!",
        "🌸 Qalbi pok, beg'ubor, mehribon singlim,\nSen bilan quvonchga to'ladi ko'nglim.\nAllohdan so'rayman senga baxt-iqbol,\nHech qachon g'am ko'rma, aziz singiljon!",
        "🎀 Kapalakdek nozik, guldek chiroyli,\nYulduzdek porloqsan, osmondek oyli.\nBaxting kulib boqsin umrbod senga,\nMening erkatoyim, qadrli {name}!"
    ],
    "singil_dilnoma": [
        "💖 <b>Sevimli Singlim {name}ga...</b>\n\nSingiljonim, sen borliging uchun hayotimiz yanada quvonchli va fayzli. Qayerda bo'lsang ham omon bo'l, eng go'zal baxtga munosibsan!",
        "🌷 <b>Erkatoyim {name}ga dilnoma...</b>\n\nSinglim, hayotda qanday vaziyat bo'lishidan qat'i nazar, seni doimo qo'llab-quvvatlaydigan va himoya qiladigan yaqining borligini unutma!"
    ],
    "aka_bday": [
        "🛡️ Tog'dek tayanchim Akajonim {name}, tug'ilgan kuningiz muborak bo'lsin! Siz borligingiz uchun o'zimni doimo himoyalangan va kuchli his qilaman. Martabangiz bundan-da ulug' bo'lsin!",
        "🎂 Qadrli Akam {name}, tavallud ayyomingiz qutlug' bo'lsin! Mustahkam sog'lik, oilaviy baxt va barcha ishlaringizda ulkan zafarlar tilayman!",
        "🏆 Mard va jasur Akajonim {name}, tug'ilgan kuningiz bilan tabriklayman! Omad hamisha hamrohingiz bo'lsin, boshingiz omon bo'lsin!"
    ],
    "aka_sher": [
        "👑 Otamdan keyingi suyanchim, tog'im,\nSiz bilan gullaydi hayotim bog'im.\nBaxtimizga doimo sog'-omon bo'ling,\nMard va jasur Akam, qadrli {name}!",
        "🌟 Yelkadosh, mehribon, g'amxo'r Akajon,\nSizga yarashadi shon-u shavkatlar.\nBaxtingiz kulib boqsin har qachon,\nHamroh bo'lsin sizga faqat omadlar!"
    ],
    "aka_dilnoma": [
        "🤝 <b>Qadrdon Akajonimga...</b>\n\nAziz Akam {name}, hayotning har qanday sinovida yonimda turganingiz, maslahat va dalda berganingiz uchun sizdan bir umr minnatdorman. Boshimiz omon bo'lsin!",
        "🛡️ <b>Suyanchim {name}ga dilnoma...</b>\n\nAkajon, sizning mardligingiz va adolatliligingiz men uchun doimo namuna bo'lib kelgan. Sizdek akam borligidan cheksiz faxrlanaman!"
    ],
    "uka_bday": [
        "🚀 Qadrdon Ukam {name}, tug'ilgan kuning muborak bo'lsin! Yigitlik g'ururing, mardliging va intilishing hech qachon so'nmasin. Oldingga qo'ygan barcha katta maqsadlaringga yetishgin!",
        "🎂 Azamat Ukajonim {name}, tavallud ayyoming qutlug' bo'lsin! Omad, sog'lik va baxt hamisha hamrohing bo'lsin. Biz sen bilan faxrlanamiz!",
        "🔥 Ishongan tog'im Ukam {name}, tug'ilgan kuning bilan! Hayot yo'llaring hamisha ravon, do'stlaring sadoqatli, kelajaging esa porloq bo'lsin!"
    ],
    "uka_sher": [
        "🌟 Yelkadosh qanotim, aziz ukajon,\nSenga tilayman men baxt va omadlar.\nMard va jasur bo'lib ulg'aygin har on,\nSeni kutib tursin ulkan zafarlar, {name}!",
        "🔥 Ko'zlaringda yonib tursin shijoat,\nQadamingdan unib chiqsin saodat.\nBaxtimizga sog'-omon bo'l, ukajon,\nSenga yor bo'lsin-a doim halovat!"
    ],
    "uka_dilnoma": [
        "💪 <b>Aziz Ukajonim {name}ga...</b>\n\nUkam, sen mening eng yaqin do'stim va qanotimsan. Hayotda doimo boshing baland, yo'ling ochiq bo'lsin. Har qanday vaziyatda yoningda ekanimni unutma!",
        "🌟 <b>Ishongan qanotim {name}ga...</b>\n\nUkajon, sening yutuqlaringni ko'rish men uchun eng katta quvonch. Doimo shunday halol, g'ayratli va mehribon bo'lib qolgin!"
    ],
        "child_bday": [
        "👶🎉 Hayotim mazmuni, jigarbandim {name}, tug'ilgan kuning muborak bo'lsin! Seni dunyoga keltirgan kunimiz — eng baxtli kunimiz. Umring uzoq, rizqing butun, iqboling baland bo'lsin!",
        "🎂 Ko'zimning nuri, aziz farzandim {name}! Tavallud ayyoming qutlug' bo'lsin. Sog'-salomat, aqlli, el-yurtga foydasi tegadigan komil inson bo'lib ulg'aygin!",
        "🌟 Mening eng katta baxtim — {name}! Tug'ilgan kuning bilan tabriklayman. Alloh seni yomon ko'zlardan asrasin, barcha ezgu orzularingga yetishgin!"
    ],
    "child_sher": [
        "🌸 Hayotimning mazmuni, ko'zimning nuri,\nQalbimning quvonchi, faxrim, g'ururi.\nAllohim asrasin seni har qachon,\nBaxtli bo'l umrbod, aziz {name}!",
        "✨ Sen borsan — dunyoda eng boy insonman,\nSening kulging bilan shod-u xandonman.\nYo'llaring hamisha nurafshon bo'lsin,\nMening jigarbandim, jonim {name}!"
    ],
    "child_dilnoma": [
        "❤️ <b>Jigarbandim {name}ga dilnoma...</b>\n\nBolajonim, sen hayotimizga kirib kelganingdan beri uyimiz nurga, qalbimiz esa cheksiz mehrga to'ldi. Qayerda bo'lsang ham Alloh panohida bo'l, biz seni juda yaxshi ko'ramiz!",
        "🌟 <b>Ko'zimning oq-u qorasi {name}ga...</b>\n\nFarzandim, hayotda doimo to'g'riso'z, mehribon va kuchli bo'l. Biz sening har bir yutug'ingdan quvonamiz va har doim yoningdamiz!"
    ],
    "love_bday": [
        "❤️ Hayotim mazmuni {name}, tug'ilgan kuningiz muborak bo'lsin! Sizni uchratgan kunim — mening eng baxtli kunim. Yuzingizdan tabassum, qalbingizdan mehr hech qachon arimasin. Sizni cheksiz sevaman!",
        "🌹 Go'zalim {name}, tavallud ayyomingiz qutlug' bo'lsin! Baxtimga doimo sog'-salomat bo'ling, birgalikda uzoq va baxtli umr kechirish nasib etsin!",
        "💍 Mening taqdirim, eng yaqin insonim {name}! Tug'ilgan kuningiz bilan tabriklayman. Har bir kunimiz bugungidek mehr va quvonchga to'la bo'lsin!"
    ],
    "love_sher": [
        "💖 Yuragimning tanho egasi o'zing,\nBaxtimga charog'on yulduzim, ko'zim.\nSeni sevaman deb aytmoqqa har dam,\nSenga atalgandir har shirin so'zim, {name}!",
        "🌹 Ko'zlaringda ko'rdim baxtning rangini,\nSo'zlaringda tuydim mehr taftini.\nDunyo kezib topgan eng katta baxtim —\nAlloh menga bergan sendek yorimni!",
        "💞 Sensiz o'tgan kunim mazmunsiz go'yo,\nSen bilan nurafshon bu yorug' dunyo.\nQalbimning malikasi, yagona yorim,\nSeni baxtli qilay umrbod, {name}!"
    ],
    "love_dilnoma": [
        "💌 <b>Yuragim egasi {name}ga dilnoma...</b>\n\nAzizim, hayotimga kirib kelganingizdan beri har bir kunim bayramga aylandi. Sizning mehringiz va tabassumingiz menga eng katta kuch beradi. Sizni borligingizcha yaxshi ko'raman!",
        "🌙 <b>Sog'inch va mehr maktubi...</b>\n\nQadrdonim {name}, ba'zan bir og'iz shirin so'zingiz butun kunlik charchoqlarimni chiqarib yuboradi. Mening eng go'zal taqdirim o'zingizsiz!",
        "❤️ <b>Qalbim tubidagi izhor...</b>\n\nAzizim {name}, agar hayotni qayta boshlash imkoni berilganida ham, hech ikkilanmay yana sizni tanlagan bo'lardim. Baxtimga doimo omon bo'ling!"
    ],
    "friend_bday": [
        "🎉 Qadrdon do'stim {name}, tug'ilgan kuning muborak bo'lsin! Do'stligimiz abadiy bo'lsin, cho'ntaging daromadga, uying quvonchga, qalbing esa xotirjamlikka to'lsin!",
        "🎂 Chin do'stim {name}, tavallud ayyoming bilan tabriklayman! Yaxshi-yomon kunlarda doimo yelkadosh bo'lib yuraylik. Omad hamisha senga kulib boqsin!",
        "🤝 Eng ishongan do'stim {name}, tug'ilgan kuning qutlug' bo'lsin! Martabang ulug', taning sog', oilang doimo tinch va totuv bo'lsin!"
    ],
    "friend_sher": [
        "🤝 Yaxshi kunda hamma hamroh bo'ladi,\nSinov kelsa, chin do'st yonda qoladi.\nBorligingga shukur, qadrdon do'stim,\nSendek inson dardga malham bo'ladi, {name}!",
        "🌟 Do'stlik — bu oltindan qimmat xazina,\nSinovlarda toblanar har bir soniya.\nSadoqatli do'stim, omon bo'l doim,\nYelkadosh bo'laylik har bir g'oyaga, {name}!"
    ],
    "friend_dilnoma": [
        "🌟 <b>Chin do'stim {name}ga...</b>\n\nHayotda hamma narsani topish mumkin, lekin og'ir kunda yoningda turadigan haqiqiy do'stni topish qiyin. Borliging uchun rahmat, do'stim!",
        "🤝 <b>Qadrdonimga samimiy so'zlar...</b>\n\nDo'stim {name}, yillar o'tsa ham oramizdagi hurmat va oqibat hech qachon yo'qolmasin. Senga eng yaxshi tilaklarni tilayman!"
    ],
    "ustoz_bday": [
        "📚 Aziz ustozim {name}, tug'ilgan kuningiz muborak bo'lsin! Bizga bergan bilimingiz, sabr-toqatingiz va mehringiz uchun bir umr ta'zimdamiz. Shogirdlaringiz kamolini ko'rib, uzoq yillar sog'-omon yuring!",
        "🍎 Qadrli ustoz {name}, tavallud ayyomingiz qutlug' bo'lsin! Mash'ala kabi yonib, o'zgalar yo'lini yoritishdek sharafli va mashaqqatli kasbingizda ulkan zafarlar tilayman!"
    ],
    "ustoz_sher": [
        "📚 Ilm bog'in obod etgan bog'bonsiz,\nZulmatlarni yoritguvchi quyoshsiz.\nShogirdlar baxtiga sog' bo'ling doim,\nEng ulug' martaba — aziz Ustozsiz, {name}!",
        "🌷 Har bir harfni mehr bilan o'rgatgan,\nHayot yo'llarida to'g'ri yo'l tutgan.\nTa'zimdamiz sizga umrbod, Ustoz,\nBaxtimizga omon bo'ling, {name}!"
    ],
    "ustoz_dilnoma": [
        "🙏 <b>Hurmatli Ustozim {name}ga dilnoma...</b>\n\nAziz Ustoz, bugun hayotda erishayotgan har bir yutug'imda sizning mehnatingiz va o'gitlaringiz bor. Sizdan bir umr minnatdorman, sog'-salomat bo'ling!"
    ]
}
MENUS = {
    "🌸 Onajonim": ("ona", "Onajonim"),
    "👑 Otajonim": ("ota", "Otajonim"),
    "👵👴 Buvi va Bobom": ("buvi", "Buvi va Bobom"),
    "👶 Farzandim": ("child", "Farzandim (O'g'lim / Qizim)"),
    "🌷 Opajonim": ("opa", "Opajonim"),
    "🎀 Singlim": ("singil", "Singlim"),
    "🛡️ Akajonim": ("aka", "Akajonim"),
    "🚀 Ukajonim": ("uka", "Ukajonim"),
    "❤️ Sevimli insonim": ("love", "Sevimli insonim"),
    "🤝 Do'stim / Qadrdonim": ("friend", "Do'stim / Qadrdonim"),
    "📚 Ustozim": ("ustoz", "Ustozim"),
}

def main_menu():
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="🌸 Onajonim"), KeyboardButton(text="👑 Otajonim")],
            [KeyboardButton(text="👵👴 Buvi va Bobom"), KeyboardButton(text="👶 Farzandim")],
            [KeyboardButton(text="🌷 Opajonim"), KeyboardButton(text="🎀 Singlim")],
            [KeyboardButton(text="🛡️ Akajonim"), KeyboardButton(text="🚀 Ukajonim")],
            [KeyboardButton(text="❤️ Sevimli insonim"), KeyboardButton(text="🤝 Do'stim / Qadrdonim")],
            [KeyboardButton(text="📚 Ustozim"), KeyboardButton(text="✏️ Ismni sozlash")],
            [KeyboardButton(text="🎲 Tasodifiy tabrik / she'r")]
        ],
        resize_keyboard=True
    )

@dp.message(CommandStart())
async def cmd_start(message: types.Message):
    await message.answer(
        f"Assalomu alaykum, <b>{message.from_user.first_name}</b>! 🌸\n\n"
        "Yaqinlaringiz uchun eng samimiy <b>Tug'ilgan kun tabriklari</b>, <b>Dilnomalar</b> va <b>Chiroyli she'rlar</b> to'plamiga xush kelibsiz!\n\n"
        "💡 <i>«✏️ Ismni sozlash» tugmasi orqali ism kiritsangiz, barcha matnlar o'sha ism bilan chiqadi.</i>\n\n"
        "Kimni tabriklamoqchisiz? Tanlang 👇",
        parse_mode="HTML",
        reply_markup=main_menu()
    )

@dp.message(F.text == "✏️ Ismni sozlash")
async def set_name_menu(message: types.Message, state: FSMContext):
    await state.set_state(NameState.waiting_for_name)
    await message.answer("✍️ Tabrik yoki dilnoma kimga atalgan? <b>Ismini yozing:</b>", parse_mode="HTML")

@dp.message(NameState.waiting_for_name)
async def save_name(message: types.Message, state: FSMContext):
    name = message.text.strip()
    data = await state.get_data()
    pending = data.get("pending_key")
    await state.update_data(target_name=name)
    await state.set_state(None)
    if pending:
        await send_text(message, pending, name)
    else:
        await message.answer(f"✅ Saqlandi! Endi barcha matnlar <b>«{name}»</b> ismiga moslab chiqariladi.", parse_mode="HTML", reply_markup=main_menu())

@dp.message(F.text.in_(MENUS.keys()))
async def person_selected(message: types.Message):
    prefix, title = MENUS[message.text]
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🎂 Tug'ilgan kun tabrigi", callback_data=f"show_{prefix}_bday")],
        [InlineKeyboardButton(text="📜 Chiroyli she'r", callback_data=f"show_{prefix}_sher")],
        [InlineKeyboardButton(text="💌 Yurakdan chiqqan dilnoma", callback_data=f"show_{prefix}_dilnoma")]
    ])
    await message.answer(f"✨ <b>{title}</b> uchun qaysi turdagi matn kerak?", parse_mode="HTML", reply_markup=kb)

async def send_text(target, key: str, name: str, edit: bool = False):
    chosen = random.choice(BAZA.get(key, ["Bayramingiz muborak, {name}!"])).format(name=name)
    clean_share = chosen.replace("<b>", "").replace("</b>", "")
    kb = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="🔄 Boshqa variant", callback_data=f"show_{key}"),
         InlineKeyboardButton(text="✏️ Ism qo'yish", callback_data=f"askname_{key}")],
        [InlineKeyboardButton(text="📤 Yaqin insonga yuborish", switch_inline_query=clean_share)]
    ])
    msg = f"{chosen}\n\n<i>💡 Nusxa olish uchun matn ustiga bosing.</i>"
    if edit:
        await target.edit_text(msg, parse_mode="HTML", reply_markup=kb)
    else:
        await target.answer(msg, parse_mode="HTML", reply_markup=kb)

@dp.callback_query(F.data.startswith("show_"))
async def cb_show(callback: types.CallbackQuery, state: FSMContext):
    key = callback.data.replace("show_", "")
    data = await state.get_data()
    await send_text(callback.message, key, data.get("target_name", "qadrdonim"), edit=True)
    await callback.answer()

@dp.callback_query(F.data.startswith("askname_"))
async def cb_askname(callback: types.CallbackQuery, state: FSMContext):
    await state.update_data(pending_key=callback.data.replace("askname_", ""))
    await state.set_state(NameState.waiting_for_name)
    await callback.message.answer("✍️ Matn ichiga kimning <b>ismini</b> qo'yib beray?", parse_mode="HTML")
    await callback.answer()

@dp.message(F.text == "🎲 Tasodifiy tabrik / she'r")
async def random_text(message: types.Message, state: FSMContext):
    data = await state.get_data()
    await send_text(message, random.choice(list(BAZA.keys())), data.get("target_name", "qadrdonim"))

async def health(request):
    return web.Response(text="Bot ishlamoqda!")

async def start_web():
    app = web.Application()
    app.router.add_get("/", health)
    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "0.0.0.0", int(os.getenv("PORT", 8080)))
    await site.start()

async def main():
    await start_web()
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
    
