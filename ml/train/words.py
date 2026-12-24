"""Made-up building blocks for the practice sentences. Common names and places, no real person."""

import json
import re
from pathlib import Path

from names import FIRST_NAMES, LAST_NAMES

# Sounds for invented names. They teach the model to use the sentence, not only a list of names.
SYLLABLES = """
va ra ni sha ka mi ta de vi pra shi ya na la su ma ri ja go pa an hi bha ku ven na sa ro me dha gi ru
""".split()
ENDINGS = "sh nt ka ja nya li van raj deep mati endra ita esh wari dev kar ankar an i a".split()

AREAS = """
Gandhi_Nagar Nehru_Nagar Shastri_Nagar Rajendra_Nagar Vikas_Puri Lajpat_Nagar Ashok_Vihar Model_Town
Civil_Lines Sadar_Bazar Karol_Bagh Malviya_Nagar Indira_Nagar Gomti_Nagar Aliganj Hazratganj Salt_Lake
Behala Ballygunge Park_Circus Garia Dum_Dum Kothrud Viman_Nagar Hadapsar Baner Aundh Andheri_East
Borivali_West Ghatkopar Kandivali Dadar Mulund Koramangala Jayanagar Indiranagar Whitefield BTM_Layout
HSR_Layout Rajajinagar Malleshwaram T_Nagar Adyar Velachery Anna_Nagar Mylapore Tambaram Ameerpet
Kukatpally Madhapur Dilsukhnagar Begumpet Banjara_Hills Maninagar Navrangpura Satellite Vastrapur Adajan
Vaishali_Nagar Mansarovar Tilak_Nagar Rani_Bazar Arera_Colony MP_Nagar Vijay_Nagar Palasia Boring_Road
Kankarbagh Patliputra_Colony Ashiana_Nagar Lalpur Doranda Beltola Six_Mile Ganeshguri Pattom Kowdiar
Edappally Kaloor Vyttila Sector_14 Sector_22 Sector_62 Phase_2 Rajarhat Sarjapura Peelamedu
Gandhipuram Saibaba_Colony Srirangam KK_Nagar Ram_Nagar Shivaji_Nagar Subhash_Nagar Azad_Nagar
""".split()

STREETS = """
MG_Road Station_Road Temple_Street Church_Street Link_Road Ring_Road Market_Road School_Lane Hospital_Road
Mandir_Marg Masjid_Gali Bank_Colony Main_Road Cross_Road Lake_View_Road Park_Street College_Road
Post_Office_Road Canal_Road Gurudwara_Road Railway_Colony SV_Road FC_Road Nehru_Marg Tilak_Path
Gandhi_Marg Patel_Road Subhash_Marg Ambedkar_Road Vivekananda_Street Kamaraj_Salai Mount_Road
Sardar_Patel_Marg Shivaji_Path Laxmi_Road Bus_Stand_Road Old_Mill_Road Fort_Road Beach_Road Hill_Road
""".split()

BUILDINGS = """
Sai_Residency Shanti_Apartments Green_Park_Heights Lotus_Towers Ganga_Niwas Krishna_Kunj Om_Sadan
Sunrise_Enclave Royal_Residency Silver_Oaks Palm_Grove Lakshmi_Nilayam Shiv_Bhavan Maple_Heights
Pearl_Apartments Golden_Nest Rose_Villa Sagar_Darshan Ashirwad_Society Vrindavan_Society Surya_Towers
Hill_View_Apartments Orchid_Residency Balaji_Heights Anand_Bhavan Mayur_Complex Prestige_Meadows
Gokul_Dham Tulsi_Vihar Siddhi_Apartments Godavari_Block Ivory_Homes
""".split()

LANDMARKS = """
SBI_ATM Hanuman_Mandir City_Mall Government_School Bus_Stand Petrol_Pump Shiv_Mandir Water_Tank
Railway_Station Jama_Masjid Big_Bazaar Post_Office Police_Station Metro_Station Ganesh_Temple
Community_Hall Apollo_Pharmacy Reliance_Fresh Sai_Baba_Mandir Old_Bus_Depot Medical_College Flyover
Clock_Tower St_Marys_Church Panchayat_Office Milk_Booth
""".split()

VILLAGES = """
Rampur Sikandarpur Kheri_Kalan Chandpur Devgaon Pipariya Nandgaon Bishanpur Mohanpur Islampur Kotwa
Belgaon_Khurd Hasanpur Madhopur Tilakpur Jalalpur Fatehgarh Sultanpur_Kalan Bhimavaram_Palle
Chinnakovil Melur Perumbakkam Kattupalayam Sonarpur Haripur Lakshmipur
""".split()

CITIES = """
Delhi New_Delhi Mumbai Navi_Mumbai Pune Nagpur Nashik Thane Bengaluru Bangalore Mysuru Chennai Coimbatore
Madurai Salem Trichy Hyderabad Warangal Vijayawada Visakhapatnam Guntur Kolkata Howrah Siliguri Durgapur
Ahmedabad Surat Vadodara Rajkot Jaipur Jodhpur Udaipur Kota Ajmer Lucknow Kanpur Varanasi Agra Meerut
Ghaziabad Noida Prayagraj Patna Gaya Muzaffarpur Ranchi Jamshedpur Dhanbad Bhopal Indore Gwalior Jabalpur
Raipur Bilaspur Bhubaneswar Cuttack Guwahati Shillong Aizawl Imphal Kochi Thiruvananthapuram Kozhikode
Thrissur Chandigarh Ludhiana Amritsar Jalandhar Gurugram Faridabad Panipat Dehradun Haridwar Shimla Jammu
Srinagar Panaji Margao Puducherry
Agartala Ahmednagar Akola Alappuzha Aligarh Alwar Ambala Amravati Anand Anantapur Arrah Asansol Aurangabad
Azamgarh Baddi Bahraich Balasore Ballari Banda Bankura Baramati Bardhaman Bareilly Baripada Barmer Bathinda
Beawar Begusarai Belagavi Berhampur Bharatpur Bharuch Bhavnagar Bhilai Bhilwara Bhiwandi Bhiwani Bhuj Bidar
Bikaner Bokaro Bongaigaon Budaun Bulandshahr Burhanpur Chandrapur Chhapra Chhindwara Chikkamagaluru Chittoor
Chittorgarh Churu Cuddalore Darbhanga Darjeeling Davanagere Deoghar Deoria Dewas Dhar Dharamshala Dharwad
Dhule Dibrugarh Dimapur Dindigul Eluru Erode Etawah Faizabad Fatehpur Firozabad Gandhidham Gandhinagar
Gangtok Giridih Gonda Gorakhpur Guna Guntakal Hajipur Haldia Haldwani Hapur Hassan Hathras Hazaribagh Hisar
Hosur Hubballi Itanagar Itarsi Jaisalmer Jalgaon Jalna Jamnagar Jaunpur Jhansi Jhunjhunu Jind Jorhat
Junagadh Kadapa Kaithal Kakinada Kalaburagi Kalimpong Kannur Kanchipuram Karaikal Karimnagar Karnal Karur
Kasaragod Katihar Khammam Khandwa Kharagpur Kohima Kolhapur Kollam Kottayam Kullu Kurnool Kurukshetra Latur
Leh Lonavala Mahbubnagar Malda Malegaon Mandi Mandya Mangaluru Manipal Mirzapur Moradabad Morbi Motihari
Munger Nadiad Nagercoil Nanded Navsari Neemuch Nellore Nizamabad Ongole Palakkad Palanpur Pali Palwal
Pathankot Patiala Phagwara Pilibhit Porbandar Port_Blair Purnia Puri Raichur Rajahmundry Ratlam Ratnagiri
Rewa Rewari Roorkee Rourkela Saharanpur Samastipur Sambalpur Sangli Satara Satna Shahjahanpur Shivamogga
Sikar Silchar Silvassa Sirsa Sitapur Siwan Solapur Sonipat Tezpur Thanjavur Thoothukudi Tinsukia Tirunelveli
Tiruppur Tumakuru Tura Udupi Ujjain Una Unnao Valsad Vapi Vellore Vidisha Vizianagaram Yamunanagar Yavatmal
""".split()

STATES = """
Maharashtra Karnataka Tamil_Nadu Telangana Andhra_Pradesh Kerala Gujarat Rajasthan UP Uttar_Pradesh Bihar
Jharkhand West_Bengal Odisha Assam Punjab Haryana Uttarakhand Madhya_Pradesh MP Chhattisgarh Goa
""".split()

# Sentences. {name} and {address} are private. Everything else in curly brackets is not.
NAME_SENTENCES = """
My name is {name}.
my name is {name} and I need help with my loan
I am {name} from {city}.
Hi, this is {name}
Hello sir, {name} here. I wanted to ask about the refund.
Please write a leave letter for {name}.
Write a complaint letter from {name} to the bank manager.
Regards, {name}
Thanks and regards {name}
Yours faithfully, {name}
{name} is my sister and she lives in {city}.
My brother {name} lost his job last month
Can you draft an email to {name} about the meeting on {day}?
Tell {name} that the payment of Rs {amount} is done.
I have a meeting with {name} at {time}.
The account holder is {name}.
Patient name: {name}
Name: {name}
Customer {name} called twice about the order
My landlord {name} is not returning the deposit of {amount} rupees.
Dr {name} told me to take rest for {number} days.
My teacher Mrs {name} gave me {number} marks less.
Summarise this: {name} joined the company in {month} and left in {month}.
Is {name} a good name for a website?
Dear {name}, thank you for your message
{name} and {name} are getting married in {month}
I transferred {amount} to {name} by mistake, what should I do?
How do I add {name} as a nominee in my policy?
my husband {name} has fever since {day}
Mr {name} will come on {day}
This resume belongs to {name}, a student from {city}
The seller {name} is not replying to me
I spoke to {name} in customer care
{name} ne mujhe {amount} rupaye diye the
mera naam {name} hai
mera naam {name} hai aur main {city} se hu
main {name} bol raha hu
main {name} bol rahi hoon {city} se
{name} bhai ko message likhna hai
{name} ji ko thank you letter likh do
mere papa ka naam {name} hai
meri mummy {name} ko chutti chahiye
mere dost {name} ka birthday {day} ko hai
{name} ke liye leave application likho
{name} se baat hui kya?
kal {name} aaya tha ghar pe
{name} aur {name} dono {city} ja rahe hai
bhai {name} ka number nahi lag raha
customer ka naam {name} hai, order {day} ko aayega
account {name} ke naam pe hai
mera beta {name} class {number} me padhta hai
humare manager {name} chutti nahi de rahe
{name} didi ne bola ki form bhar do
ye complaint {name} ki taraf se hai
{name} ko {amount} rupaye wapas karne hai
naam {name} umar {number} saal
doctor {name} se {time} ka appointment hai
hey its {name}, sorry for the late reply
hey {name} here, are you free on {day}?
ask {name} to send me the file
please forward this to {name} and {name}
{name} was very rude to me yesterday
{name} won the first prize in the competition
{name} submitted the report late again
{name} said that the shop is closed on {day}
I think {name} is angry with me
What should I buy for {name} on her birthday?
Write a poem for my friend {name}
I, {name}, promise that everything here is true.
From: {name}
To: {name}
Sent by {name} on {day}
The driver {name} was late by {number} hours
The tenant {name} has not paid the rent since {month}
Our team has {name}, {name} and {name}.
Congratulate {name} on the new job
Interview notes: {name} was good but nervous
Legal notice against {name} for not paying {amount}
son of {name}, aged {number}
wife of {name}
Signed by {name}
It was {name} who broke the window
Without {name} we cannot finish the project
What did {name} say about my application?
Our neighbour {name} plays loud music at night
Can you find a nickname for {name}?
The nurse {name} was kind to my mother
{name}, please call me back today
Witness: {name}
Complaint about {name} from the billing department
Feedback for {name}: very helpful and quick
aap {name} se mil lijiye
{name} ka pension ruka hua hai
{name} ki shadi {month} me hai
{name} gir gaya tha, hospital le gaye
{name} ne paise nahi diye abhi tak
{name} ko samjhao yaar
main {name} ka bhai hu
main {name} ki behen hoon
form me naam {name} hona chahiye
{name} ka dhaba kaha hai
aaj {name} nahi aaya college
{name} aur main ek hi class me hai
{name}, phone {phone}, email {email}
Contact {name} on {phone}
{name} ka number {phone} hai
Name {name}, PAN {pan}
{name} ka aadhaar {aadhaar} hai
sir mera naam {name}, mujhe job chahiye
{name} bahut accha gaata hai
kya {name} online hai?
{name} se {amount} lene hai mujhe
humari teacher {name} bahut strict hai
padosi {name} roz jhagda karta hai
{name} ko birthday wish kaise karu
{name} ne resign kar diya {month} me
meri dost {name} {city} me rehti hai
My {relation} {name} is visiting us on {day}
{name} is my {relation}
my {relation} {name} needs a job in {city}
What can I gift my {relation} {name}?
My {relation}, {name}, wants to open a shop in {city}
Is it okay to call {name} at {time}?
Did {name} pay the {amount} or not?
{name} and I had a fight on {day}
{name}, {name} and {name} want to split a bill of {amount}
Attendees: {name}, {name}, {name}
Team A: {name}, {name}. Team B: {name}, {name}.
- {name}{newline}- {name}{newline}- {name}
cc: {name}, {name}
{name} / {phone}
{name} - {phone} - {city}
{name} ({city})
{name}, {number}, {city}
Approved by {name} on {date}
Assign ticket {id} to {name}
Assigned to: {name}
name,city{newline}{name},{city}{newline}{name},{city}
{"name": "{name}", "age": {number}}
user = "{name}"
print("Hello {name}")
username {name} already exists
SELECT * FROM staff WHERE name = '{name}'
owner={name} status=open id={id}
Write a thank you mail to {name}, who drove us to {city}
Reply to {name}: I will call you at {time}
Reply to {name} and say no politely
Say sorry to {name} for me
How should I introduce {name} to my parents?
What does {name} mean as a name?
How do you pronounce {name}?
Suggest a middle name for {name}
Wish {name} a happy anniversary
Happy birthday {name}!
Good morning {name}, hope you slept well
Thank you {name} for everything
Best wishes, {name}
Love, {name}
Sincerely, {name}
Hi {name}, can we move the call to {time}?
Hello {name}, your parcel {id} is ready
Namaste {name}, please send the papers
{name} scored {number} goals on {day}
{name} is allergic to peanuts, what can she eat?
{name} is {number} years old and loves dinosaurs
{name} works in a hospital in {city}
{name} from the bank phoned me about the loan
Someone called {name} keeps messaging me
A man named {name} came to my door on {day}
the girl next door, {name}, sings very well
our {relation} {name} did a good job, how do I praise him?
Is {name} still working with you?
I miss {name} so much
I am meeting {name} and {name} for lunch
{name}'s birthday is on {date}
{name}'s phone is switched off
Correct the name of my {relation}: it is {name}
The bill is in the name of {name}
Passenger: {name}, seat {number}
Nominee: {name}, relation: {relation}
Father's name: {name}{newline}Mother's name: {name}
Applicant {name}, roll no {id}
Invoice for {name}, amount {amount}
Paid {amount} to {name} on {date}
{name} owes me {amount}
Received with thanks from {name} a sum of {amount}
Please add {name} to the group
Remove {name} from the list
Who has better marks, {name} or {name}?
{name} will check the budget by {day}
{name} asked for a refund twice
{name} has resigned, draft an announcement
Write a story in which {name} finds an old map
Write a bedtime story where {name} meets a tiger
My name isn't {name}, please correct it
Call {name} back before {time}
Ask {name} if the room is free
This is {name} speaking
It's me, {name}
Speaker: {name}, topic: {thing}
Photo by {name}
posted by {name} at {time}
{name}: I will be late{newline}{name}: ok no problem
{rishta} {name} {city} ja rahe hai
{rishta} {name} ko {amount} rupaye dene hai
{rishta} {name} ke liye kuch accha batao
{rishta} {name} bimar hai, chutti ki arzi likho
{rishta} {name} ne naya phone liya hai
{name} kab aayega?
{name} ko phone karo
{name} ko bata dena ki main late hu
{name} se pucho kitna time lagega
{name} ke sath movie jaana hai {day} ko
{name} ka exam kaisa gaya
{name} ki tabiyat kaisi hai
{name} naam ka matlab kya hota hai
{name}, {name} aur {name} ko bula lo
{name} ya {name}, kaun jeeta?
arre {name}, sun na
{name} yaar, please reply kar
suno {name}, khana kha liya?
{name} ko sorry bolna hai, kya likhu
{name} gussa hai mujhse
{name} ki dukaan {city} me hai
aaj {name} ka janamdin hai
{name} ke papa {name} se milna hai
mai {name}, class {number} ka student
{name} ne {time} bulaya hai
{name} ko udhaar mat dena
{name} wala message wapas bhejo
{name} ke ghar pe function hai {day} ko
{name} ki salary {amount} hai
{name} ko job mil gayi, badhai do
{name} ka form bharna hai, umar {number}
suno beta {name}, padhai karo
{name} ke baare me do line likho
kya {name} sach bol raha hai?
{name} aur uska bhai {name} {city} me rehte hai
{name} se rishta pakka ho gaya
electrician {name} kal aayega kya
{name} ka khata {number} saal purana hai
{name} ko English me kaise bolu ki kaam acha nahi hai
{name} tumhara order aa gaya hai
mere sath {name} bhi aa raha hai
{name} ke liye ladka dhundh rahe hai, biodata likho
ye photo {name} ki hai
{name} ko class {number} me admission chahiye
""".strip().splitlines()

ADDRESS_SENTENCES = """
My address is {address}
I live at {address}.
Please deliver it to {address} before {day}.
Address: {address}
Send the parcel to {address}
Write a letter to change my address to {address}.
The shop is at {address}, near my office.
We moved to {address} in {month}.
Our new office: {address}
Is it safe to live in {address}?
The property at {address} is for rent at {amount} per month
Pickup from {address} at {time}
Please update the delivery address. New address is {address}. Thank you.
How do I register a rent agreement for {address}?
There is no water supply at {address} since {day}
Technician should visit {address} on {day}.
Billing address - {address}
mera address {address} hai
mera ghar {address} me hai
main {address} me rehta hu
hum {address} me rehte hai
parcel {address} pe bhej do
ye address hai {address}
pata: {address}
order {address} par deliver karna hai {day} tak
naya address {address} update kar do
shop ka address {address} hai
{address} me bijli nahi hai {day} se
gas connection {address} pe chahiye
courier wala {address} nahi dhund pa raha
Current residence is {address}
You can come to {address}
Drop me at {address} please
The new office is in {address} since {month}
Find the distance from {address} to the airport
The wifi at {address} is terrible
Site visit on {day} at {address}
My hostel is in {address}
The function is at {address} on {day}, {time}
Permanent address: {address}
humara office {address} me shift ho gaya
ghar ka pata likho {address}
{address} ka rehne wala hu
{address} me paani nahi aa raha
bhaiya {address} jana hai, kitna loge?
kiraya kitna hai {address} me?
plumber ko {address} bhej dijiye
Address {address}, phone {phone}
{address}. Call {phone}
Order {id} should go to {address}
""".strip().splitlines()

BOTH_SENTENCES = """
I am {name} and I live at {address}.
{name}, {address}
To, {name}, {address}. Subject: electricity bill of Rs {amount}
Name: {name} Address: {address}
Ship this to {name} at {address} by {day}
Write a rent agreement between {name} and {name} for {address}.
My uncle {name} stays at {address}
Invoice to {name}, {address}, total {amount}
mera naam {name} hai aur address {address} hai
{name} ka ghar {address} me hai
{name} ko {address} pe courier bhejna hai
naam {name}, pata {address}
main {name} hu, {address} me rehta hu
{name} ke ghar jana hai, {address}
Bill to {name}, {address}
{name} has left the house at {address}
Parcel for {name}, {address}. Call before coming.
{name} ab {address} me rehti hai
{name} ka parcel {address} pe aaya
Tenant {name} moved into {address} in {month}
""".strip().splitlines()

# Nothing private in these. Many use words that are also names, or a city without an address.
PLAIN_SENTENCES = """
How do I apply for a passport in {city}?
What is the weather in {city} on {day}?
Book a train from {city} to {city} for {day}
Explain machine learning in simple words
What is the capital of {state}?
Write a short poem about the rain
I need a loan of {amount} rupees for {number} years
Is {amount} a good salary in {city}?
Give me {number} tips for my interview at a bank
My order has not arrived since {day}
The meeting is at {time} on {day}
Summarise the news from {state}
Which bus goes from {city} to the airport?
Best places to visit in {state} in {month}
How to cook dal makhani for {number} people
Translate this into Hindi: I am very happy today
Can you check my essay about pollution in {city}?
What does the word asha mean?
There is a lot of hope and peace in this story
The river Krishna flows through {state}
Gandhi Jayanti is a holiday in October
What is the story of Ram and Sita in the Ramayana?
Is HDFC Bank open on {day}?
How do I reset my Google password?
What is the date of {thing} this year?
Is {thing} better than {thing}?
Explain {thing} in simple words
We went to {thing} and it was lovely
Write a caption for my trip to {thing}
Write ten lines about {thing}
Translate this from {thing} to {thing}
{thing} customer care is not answering
My {thing} app is not opening
{thing} means a lot to our family
How many people live in {thing}?
{thing} ka matlab kya hai?
{thing} ka recharge plan batao
{thing} aur {thing} ek saath ghoom sakte hai kya?
{thing} kab hai is saal?
{thing} pe refund kaise milega
{thing} me 10 lines likho
{thing} jane ka kharcha kitna hai
mujhe {thing} sikhna hai
{thing} ka form kaise bhare
Meet me at {time} on {day}
Meet at the station at {time}
Come on {date} at {time}
Pay before {date}
Submit the form by {date}
Remind me on {date} at {time}
Visit us on {day}
Book two tickets for {date}
Cancel my booking of {date}
Reply by {time} please
Check the status of order {id}
Send it on {date}
Join the call at {time}
Finish this before {day}
Report due on {date}
Party on {day} at {time}
Holiday on {date}
Exam from {date} to {date}
Class starts at {time}
Wake me up at {time}
Aana {day} ko {time}
Milte hai {day} ko
Jaldi aao, {time} ho gaye
Bhejo {date} tak
Suno, {day} ko chutti hai
Compare Tata and Reliance shares for me
My son is in class {number} and needs help with maths
Please write a leave letter for two days
I am a student from {city} looking for a job
Tell me about the history of the Taj Mahal
Dear sir, I want to close my account
Hello, how are you today?
Thank you so much for your help
Write an email to my manager about working from home
Python code to add two numbers
Fix the error in line {number} of my program
The flat has {number} rooms and a balcony
Is the metro running late on {day}?
Write a letter to the municipal office about the broken road
My phone fell in water, what should I do?
The rent is {amount} and the deposit is {amount}
Draft a message to my landlord about the leaking tap
How many days of leave do I have left?
What are the timings of the bank near the station?
mujhe {city} jana hai {day} ko
{city} ka mausam kaisa hai?
mera order abhi tak nahi aaya
mujhe {amount} rupaye ka loan chahiye
aaj bahut khushi ho rahi hai
paisa kab tak wapas aayega?
train {time} pe {city} pahunchegi
mera naam galat likha hai form me, kaise theek karu?
address change karne ka form kaha milega?
ghar ke paas koi accha school batao
bhai koi achhi movie batao
mummy ke liye gift kya lu?
papa ko bp hai, kya khana chahiye?
salary {amount} hai to tax kitna lagega?
kal exam hai aur kuch yaad nahi
suraj kitne baje nikalta hai {month} me?
deepak jalane ka sahi time kya hai?
mera phone kho gaya hai, sim block kaise karu?
aadhar card me naam kaise badle
pan card kitne din me aata hai
internet nahi chal raha {day} se
doctor ne {number} din ki dawai di hai
interview me kya puchte hai
{city} se {city} kitna door hai
bijli ka bill {amount} aa gaya hai
chutti ke liye application likh do
gaadi ka insurance kaise renew kare
dost ki shadi me kya pehnu
kya aap meri madad kar sakte ho
ye message samajh nahi aaya
bank wale phone nahi utha rahe
sab theek hai, dhanyavaad
kiran means a ray of light
Order no {id} was placed on {date}
Order {id} total Rs {amount}
Flipkart order {id} is delayed by {number} days
Invoice {id} dated {date} is unpaid
Ticket {id} is still open since {date}
Exam on {date} at {time}
The deadline is {date}
My PNR is {id}, is it confirmed?
Tracking number {id} shows no update
Roll number {id} result
Call me on {phone}
call {phone} or {phone} after {time}
My number is {phone} and my email is {email}
Email: {email}
Write to {email} by {date}
mera number {phone} hai
mera phone {phone} aur email {email} hai
My PAN is {pan}
PAN {pan} link nahi ho raha
aadhaar {aadhaar} update karna hai
Aadhaar {aadhaar}, PAN {pan}, mobile {phone}
Is {pan} a valid PAN?
UPI id {upi} pe bhej do
Pay {amount} to {upi}
IFSC {id} is not working
[{id}]
What is [{id}]?
def {code}(x): return x + {number}
SELECT {code} FROM {code} WHERE {code} = {number}
{code} = {code}[{number}]
const {code} = "{code}";
if {code} == {number}: print({code})
CREATE TABLE {code} ({code} INT, {code} TEXT)
{code}.{code}({number})
Error {id} in {code}.py line {number}
import {code} from {code}
marks {number}, {number}, {number}
{number} x {number} = {amount}
Room {number}, floor {number}, seat {number}
Version {number}.{number} released in {month}
password is {code}{number}
token {code}_{id}
Make it more formal
Make it a bit shorter and more friendly
Can you rewrite this in simple English?
Give me {number} more examples
Explain that again, more slowly
Continue from the last line
No, the second one was better
Change the tone, it sounds too rude
Use fewer emojis please
Put it in a table with {number} columns
Write it as a WhatsApp message
Add a subject line and one more paragraph
What do you mean by that?
Are you sure about this?
Thanks, that helps a lot
ok next question
yes do it
I want to learn swimming, where do I start?
i want to start a small business from home
I want to buy a second hand car, what should I check?
I want to sell my old phone
I want to lose {number} kg before the wedding
Should I rent or buy a flat?
How do I boil eggs without cracking them?
Why is the sky blue?
Tell me a fun fact about penguins
Write a haiku about winter
Plan a picnic for {number} children
Which vitamin is in oranges?
What is the difference between a virus and a bacteria?
Give me a recipe for lemon rice
My laptop is very slow, what can I do?
Suggest names for a pet parrot
Suggest a name for my new bakery
Correct the grammar: he go to school everyday
Write a slogan for a cleanliness drive
What should I wear to a formal dinner?
Explain the water cycle for class {number}
Write a function that checks if a number is prime
Why does my loop never end?
How to center a div in css
Sort this list from small to big: {number}, {number}, {number}
The rose is red and the grass is green
May I use this picture on my website?
Will it rain on {day}?
The sun is bright today
Mark the important lines
Hope this helps
Grace marks are given for spelling
We had a lot of joy on that trip
The bill came to {amount}
Dear customer, your account will be blocked today
Dear sir or madam
Dear diary, today was a long day
Dear team, the office is closed on {day}
To whom it may concern
Regards, the admin team
Hello world
Hi there, quick question
Good morning everyone
Is my {relation} allowed to use my insurance?
What should I tell my {relation} about the money?
My {relation} is angry with me
How do I talk to my {relation} about this?
{rishta} ko kya gift du?
{rishta} se jhagda ho gaya
{rishta} bimar hai, kya karu
isko aur formal banao
thoda aur chhota karo
ek aur example do
aur batao
samajh nahi aaya, phir se samjhao
ye wala accha hai, isko rakho
hindi me likho english me nahi
ek kavita likho barish pe
ghar me puja hai {day} ko, kya kya lana hai
mann ki shanti ke liye kya karu
bahut khushi hui sunke
kal ajeeb sapna aaya
kamre me roshni kam hai
suraj garmi me jaldi nikalta hai
chand kitna door hai dharti se
ganga nadi kahan se nikalti hai
prem kahani likho do panno ki
vijay ka matlab jeet hota hai
jyoti jalao aur andhera hatao
aarti kitne baje hoti hai mandir me
pooja ka saman kahan milega
shaam ko kya banau khane me
naya phone lena hai {amount} tak
gym jana shuru karu ya ghar pe exercise
bachche mobile bahut dekhte hai kya karu
paise kaise bachaye har mahine
baal jhad rahe hai upay batao
dahi jamane ka tarika
train cancel ho gayi, refund milega kya
mausam badal raha hai, sardi ho gayi
gussa control kaise kare
dukaan ke liye accha naam batao
kutte ka naam kya rakhu
paudhe sukh rahe hai kya karu
kal se diet shuru
{word} ke liye kya karu
{word} ke liye ek line likho
{word} ka matlab kya hai
{word} ka kharcha kitna hai
{word} ko kaise theek karu
{word} ko {time} baje bhej dena
{word} ki photo bhejo
{word} ki list banao
{word} se dar lagta hai
{word} se kya fayda hai
{word} me kya kya hota hai
{word} pe kitna paisa lagega
{word} aur {word} me se kya lu
{word} ne pareshan kar diya hai
{word} wala kaam kab hoga
{word} {word} ke liye form
{word} {word} kaise kare
{word} theek hai kya?
mujhe {word} chahiye
mere {word} me problem hai
aaj ka {word} kaisa tha
naam {word} kyu likha hai
{word} is too expensive
{word} is not working since {day}
{word} or {word}, which is better?
{word}, {word} and {word}
{word} for {number} people
{word} with {word} please
{word}: yes, {word}: no
Subject: {word} {word}
Title: {word}
Compare {word} and {word}
Dear {word}
Is {word} good for health?
Tell me about {word}
I am {word}
My {word} is broken
Write a poem about {word}
What does {word} mean?
Please send the {word} to me
Thanks for the {word}
the {word} said it is {word}
"{word}" or "{word}"?
{city} is a nice place
{city} or {city} for a holiday?
Is {city} in {state}?
I was born in {city}
She works in {city} now
{city} ki famous mithai
{city} ka ticket kitne ka hai
{city} se {time} ki bus
parso {city} pahunchna hai
City: {city}
from {city} to {city} by road
My {thing} is not working
{thing} or {thing}?
{thing} and {thing} are both fine
Regex for {thing} codes
{thing} number is wrong, what now?
{thing} ka number kaha milega
{thing}: {number}
Connection to {thing} failed
""".strip().splitlines()


def _first_exam() -> list[str]:
    """The messages of the first exam, which is only for practice now. Slots replace what was private.

    Messages that share four words in a row with the second exam are left out, so that one stays fair.
    """
    second = {run for message in _messages("exam_2.jsonl") for run in _runs_of_four(message)}
    return [m for m in _messages("test_messages.jsonl") if not second & _runs_of_four(m)]


def _messages(file: str) -> list[str]:
    slots = {"PLACE": "{city}", "API_KEY": None, "PASSWORD": None, "OTHER": None}  # None: keep the text
    lines = (Path(__file__).resolve().parents[1] / "data" / file).read_text().splitlines()
    return [
        re.sub(
            r"\[([A-Z_]+) ([^\]]+)\]",
            lambda mark: slots.get(mark[1], f"{{{mark[1].lower()}}}") or mark[2],
            json.loads(line)["message"].replace("~~", ""),
        )
        for line in lines
    ]


def _runs_of_four(text: str) -> set[str]:
    found = re.findall(r"\w+", text.lower())
    return {" ".join(found[i : i + 4]) for i in range(len(found) - 3)}


FIRST_EXAM = _first_exam()

# Ordinary words. Without many of these, the model decides that every unknown word is a name.
ENGLISH_WORDS = """
able about accept account across action active add admission advice afraid after again age agree air all
allow almost alone already always amazing angle angry animal answer any apple application apply argue arm
army around arrange arrive art article ask asleep assignment attack attend autumn average avoid award
awful baby back bad bag balance ball banana band bank basket bath battery beach bean bear beautiful bed
beef before begin behind believe bell below belt bench best better bicycle big bill bird biscuit bite
black blanket blood blue board boat body boil bone book boring borrow boss bottle bottom bowl box boy
brain branch bread break breakfast bridge bright bring broken brown brush budget build burn bus business
busy butter button buy cable cake calculate calendar call calm camera camp cancel candle capital car card
care careful carpet carry case cash castle cat catch cause ceiling centre certificate chair chance change
channel charge chart cheap check cheese chicken child chocolate choice choose circle class clean clear
clever click climate climb clock close clothes cloud club coat code coffee cold collect college colour
comfortable common company compare competition complain complete computer concert condition confident
confuse connect contact continue contract control cook cool copy corner correct cost cotton cough count
country course cover cow crazy cream create credit cricket crop cross crowd cry cup curious current
curtain customer cut cycle damage dance danger dark data date dead deal decide deep degree delay delete
delicious deliver deposit describe design desk detail develop diary dictionary diet different difficult
digital dinner direct dirty discount discuss dish doctor document dog door doubt download draw dream dress
drink drive drop dry duck dust duty early earn earth east easy eat edge education egg electric email empty
end energy engine engineer enjoy enough enter entry equal error escape evening event every exam example
excellent excited exercise expensive experience expert explain extra eye face fact fail fair fall false
family famous fan far farm fast fat fear fee feedback feel festival fever few field fight file fill film
final finance find finger finish fire first fish fit fix flag flat flight floor flower fly fog folder follow
food foot football force foreign forest forget fork form forward free fresh fridge friend front fruit full
fun funny furniture future game garden gas gate general gift girl give glad glass goal gold good grade
graph grass great green grey ground group grow guess guest guide guitar habit hair half hand handle hang
happen happy hard hat hate head headache health hear heart heat heavy height helmet help high history hit
hobby hole holiday homework honest honey horse hot hotel hour huge hungry hurry hurt husband ice idea
image important improve include income inform injury insect inside install insurance interest internet
invite island item jacket jam job join joke journey juice jump keep key kind king kitchen knee knife knock
know label lack ladder lake lamp language laptop large last late laugh law lazy lead leaf learn leather
leave left leg lemon lend less lesson level library licence lie life lift light like limit line lion list
listen little loan local lock lonely long look lose lost loud love low lucky lunch machine magazine main
make manage map mark market marriage match material maths maximum meal mean measure meat medicine meet
member memory menu message metal method middle milk mind minute mirror miss mistake mix mobile modern money
monkey month moon morning mother motor mountain mouse mouth move movie mud muscle museum music narrow nature
near necessary neck need nervous network never new news newspaper nice night noise normal north nose note
notebook nothing notice nurse object ocean offer office often oil old onion online open operation opinion
option orange order ordinary original other outside oven own pack page pain paint pair paper parents park
part partner party pass passenger past path patient pay peace pen pencil people pepper percent perfect
period permission petrol photo physics piano picture piece pig pillow pilot pink pizza place plan planet
plant plastic plate play please plenty pocket poem point police polite poor popular portfolio position
possible post pot potato power practice prepare present president press pretty price print private problem
process product profit programme project promise proper protect proud public pull pump punish pure purple
push quality quarter queen question queue quick quiet quite rabbit race radio rain raise rat reach read
ready real reason receipt recharge recipe recommend record red reduce refund refuse region regret regular
relax remember remind remove rent repair repeat reply report request rescue research respect rest
restaurant result return review reward rice rich ride right ring rise risk river road rock role roof room
rope rough round rubbish rude rule run rush sad safe salad salary sale salt same sand sauce save scared
school science scissors score screen script sea season seat second secret security see sell send sentence
serious service settle shade shake shape share sharp sheep sheet shelf shine ship shirt shock shoe shop
short shoulder shout show shower shut shy sick side sign silent silver simple sing sink sister site size
skill skin sky sleep slice slow small smart smell smile smoke smooth snake snow soap social sock soft
software soil soldier solution some song sorry sound soup sour south space speak special speech speed
spend spicy spoon sport spring square stage stairs stamp stand star start state station stay steal steel
step stick stomach stone stop store storm story straight strange street stress strong student study stupid
style subject success sudden sugar suggest suitcase summary summer sun support sure surprise swim switch
symptom syrup system table tail take talk tall tank tap task taste tax tea teach team tears technology
teeth television tell temperature temple tennis tent terrible test text thank theatre thick thief thin
thing think thirsty thought throat throw ticket tidy tie tiger tight time tiny tip tired title toast today
toe together toilet tomato tomorrow tongue tool top topic total touch tour towel tower town toy traffic
train training transfer translate travel tree trip trouble trousers true trust truth try tune turn type
ugly umbrella uncle under understand uniform university update upset urgent use useful usual vacation
value vegetable vehicle version very video view village visit voice wait wake walk wall wallet want war
warm wash waste watch water wave way weak wear weather website wedding week weight welcome well west wet
wheel white whole wide wife wild win wind window wine wing winner winter wire wise wish wonder wood wool
word work world worry wrap write wrong year yellow yesterday young zero zoo
according actually adjust adult advance adventure advert affect afford afternoon agency agenda agent aim
alarm album alive alphabet announce anniversary annoy annual another anymore anything anyway apart apologise
apology appear appointment appreciate approach approve area argument arrival aside assistant assume attach
attempt attention attitude audience audit author automatic available aware awkward background badly balcony
bargain barely basic basically bat bathroom beard beat become bedroom beginner behave belong benefit beside
besides between beyond bike bitter blame blank bless blind block blog blow bold bonus boot bored born both
bother bracket brave breath brief briefly brilliant broad bucket bug bulb bullet bunch burger cab cabinet
campaign candidate caption career careless cartoon category celebrate celebration cement central century
ceremony certain certainly chain challenge champion chapter character chat chemistry chess chips church
cinema citizen claim clap clarify classic classmate classroom client clinic clue coach coconut colleague
collection column combine comedy comfort comment committee community complaint complicated compose concept
concern conclusion conference confirm confirmation congratulations connection consider consist constant
consult contain content contest context convenient conversation convert convince cookie corridor counter
couple coupon courage court cousin craft crash creative crew crime crisis cruel culture cupboard cure curry
custom cute daily dairy daughter deadline deaf dear death debate debit debt decade decent decision declare
decline decorate decoration decrease default define definitely delight demand deny department depend depth
deserve destination destroy device diamond die direction director disagree disappear discover disease
display distance disturb divide division dizzy donate donation double dozen draft drama drawer drawing
driver drum dull during eager earlier earring economy edit editor effect effective effort eight either elder
election electricity elephant eligible else emergency emotion employee encourage engagement enormous enquiry
ensure entire entrance envelope environment essay essential estimate even eventually everybody everyday
everyone everything everywhere evidence exact exactly examine except exchange excuse exhausted exhibition
exist exit expect expense explanation explore express extend extremely factory failure faith fake fancy
fashion fault favour favourite feature fence fetch fifteen fifty figure fitness five fixed flavour flood
folk forever formal former forty fortune found four frame freedom freelance freeze frequent fried frog fuel
function funeral gadget gallery gap gather gentle genuine gesture ghost giant glasses global glue goat
gossip government graduate grammar grand grandfather grandmother gravity greet grocery growth guarantee
guard guidance guilty gym habitat haircut hammer handmade handwriting harmful harvest hello helpful hesitate
hide hire hold home hope hopefully host household housing however human humour hundred hunt idle ignore
illness immediate immediately impress improvement inbox increase independent indoor industry infection
influence informal ingredient initial inquiry inspire instead instruction internal introduce introduction
invest investment invitation invoice iron issue itself jeans jewellery jog judge junior just justice
keyboard kids kilometre kindly kindness kiss kite knowledge labour lakh landlord lane launch laundry lawyer
layer league least lecture legal length letter liability likely link lipstick liquid literature lively
living loading location logic logo loose lottery lower loyal luggage luxury mail maintain maintenance major
majority male mandatory manner manual many marathon margin mask mass master mate mathematics matter maybe
mayor mechanic media medical medium melt memorable mention mess mild mile military million minor minus
miracle miserable missing mission moment monitor monsoon mood moral mosquito most mostly motivation mouthful
much multiple mystery nail naked naughty nearby nearly neat negative neighbour neither nephew net neutral
niece nine nobody nominee none noon nope northern notification novel nowhere numb nutrition oath obey
obvious occasion occupy odd offline okay omelette once ongoing opposite optional oral orchestra organise
origin otherwise ought ourselves outcome outdoor outfit output outstanding overall overnight overtime owe
owner oxygen package paragraph parcel pardon parking participate particular passion passport password paste
patience pattern pause payment peaceful peanut pension perform perfume perhaps permanent personal persuade
pet phase phrase pickle pilgrimage pin pipe pitch plain plot plumber plural plus poetry poison policy
politics pollution pool population positive possibly postpone pour poverty powerful practical praise pray
prayer prefer pregnant premium preparation prescription presentation pretend prevent previous pride primary
prince princess principal principle priority prison prize probably procedure produce professional professor
profile progress proof properly property proposal proposed prove provide publish punctual purchase purpose
puzzle qualification quantity quarrel quit quote radish random range rare rate rather raw react realise
rebuild recent recently recognise recover rectangle reference refer reform refugee registration rehearsal
reject relation relationship relative release relevant reliable relief religion rely remaining remark remote
renew replacement represent requirement reservation resign resignation resolve resource respond response
responsibility responsible restore resume retire retirement reveal revenge revise rhyme rhythm ripe ritual
rival roast robot rocket romantic roommate root rotten routine row royal ruby rumour rural safety sailor
sample satisfied saving scale scene schedule scheme scholarship screenshot seal section select selection
self senior sense sensitive separate series servant session seven several severe sew shadow shallow shame
shampoo shelter shift shocked shortcut shorter shorten should shrink sibling sight signature silly similar
simply since single situation sixty skirt slang sleeve slim slip slogan slope slowly smartphone sneeze
society solar solid solve somebody somehow someone something sometimes somewhere soon source souvenir spare
spectacles spelling spider spill spirit split spoil sponsor spot spray squad stable stadium staff stain
stair standard starve statement statue steam steep stitch stock stranger strategy strength stretch strict
stripe structure struggle stuck studio stuff submit subscribe subscription suffer suit sum summarise sunset
supermarket supply suppose surgery surname survey swallow swear sweat sweep sweet swimming swing sympathy
syllabus tablet tailor talent target tease technical teenager temporary ten tenant tender term terrace
terrific thankful theme themselves theory therefore thirty thorough thousand thread threat three thunder
tiffin till timetable tissue tone tonight tooth toothbrush torch torn tourist trade tradition tragedy
trailer translation transparent transport trap treat treatment trend trial tribute trick trophy truly trunk
tube tuition tumble twelve twenty twice twin two typical unable unfair unfortunately unhappy union unique
unit universe unknown unless unlock until unusual upgrade upload upper upstairs urban usually vague valid
valley valuable van variety various vegetarian verify verse victory violin virus visa vision visitor vital
vocabulary volume volunteer vote waist waiter warn warranty waterfall wealth weapon weekend weekly weigh
weird wellness western whatever whenever wherever whether whisper whoever wicket widow width willing wisdom
within without witness wooden worker workshop worse worst worth wound wrist yard yawn yell yes yoga yoghurt
yourself youth zebra zip
""".split()

HINDI_WORDS = """
aaj aajkal aake aana aap aapka aasan aate aata aati abhi accha acchi achanak adat adhura agar agla aisa akela
alag andar andhera anda angrezi apna apne apni arre asar asha aur aurat awaaz baad baahar baal baarish baat
baccha bacche bachpan bada badi badhiya badla bahana bahar bahut bajar banana banao band bandar barabar
barsaat bartan batana batao bechna beemar beta beti bewakoof bhaag bhaari bhagwan bharosa bhasha bheed bhi
bhook bhool bijli billi bimari bohot bola bolna bolo bukhar bura buri chai chaku chalna chalo chamach
chand chappal charcha chashma chahiye chawal cheeni cheez chehra chhat chhota chhoti chidiya chinta chor
chot chup chutti daal daant dabba dada dadi dawa dawai dekha dekhna dekho der desh dhanda dhanyavaad dheere
dhoop dhyan diary dikkat dil dimaag din diya dobara doodh door dosti dukaan dukh duniya ek ekdum faayda faisla
fark fasal fir galat gana gande garam gareeb gari gaya geela ghadi ghanta ghar ghoda ghoomna gila godaam
gora gussa haal haath haan hafta hai halwa hamara hamesha har hava hisaab hona hoga hoon hua idhar iska ilaaj
imandar inaam intezaar itna jaan jaana jab jagah jaldi jamin janam janwar jaruri jawab jeb jhagda jhooth jo
joota kaam kaan kaash kab kabhi kachra kagaz kahan kahani kaise kaisa kal kala kam kamra kapda karna karo
karte karu kaun keemat kela khaana khabar khali khana kharab kharcha khareedna khatam khatra khel khet khidki
khilona khoon khud khush khushi kinara kisan kismat kitab kitna kitne koi kona kripya kuch kursi kyu kya
kyunki ladka ladki lagana lagta lamba larai lekin lena likhna likhu log lohaa maa machine machli madad mahina
mahnga makaan mali man mandir mann masala mast matlab mausam maza mazak meetha mehnat mehman mera mere meri
mila milna mitti mooh mota mujhe mulk mushkil naak nadi naha nahi naraz naukri naya nayi neeche neela neend
nimbu nuksan paani paas pagal pahad pahle pahunch paisa paise pakka palang pandit pankha pareshan parivaar
parso pasand patla patthar payal peela peena ped pehle pehnu pet phal phata phir phool pichle pighalna pita
pooch poora prashna puchna puchte purana pyaar pyaas raasta raat raha rahi rahe raja rang rasoi rehna rishta
roti rona roshni roz sabzi sab sabse sadak safai safed sahi saal saath sabun sachcha samaan samajh samay sapna
sardi sasta savaal shaam shaadi shakal sharam shehar shikayat shor shukriya shuru sirf sona soch subah
sukha sundar sunna suno suraj taakat taala taaza takleef talaash tamatar tarah tarika tasveer tel thak thanda
theek thoda thodi todna toh toota topi tum tumhara tyohar udaas udhar umeed upar uska usne vaada vajan
waisa wala wale wapas waqt wahan yaad yaar yahan zameen zarurat zindagi zyada
aadmi aadha aag aakhir aaram abtak achhe acha adhik agle ajeeb almari ameer anaj andaz anokha anpadh apmaan
arzi asli atta avsar baagh baarat baaten baawarchi bacchi badlo badal badnaam bahane bahas bahu baje bakri
balki bana banau bandh bandook bangla banta baraat baras bardasht barf bas basta bataiye batau batein bazaar
bechain beej beech begana behtar bekaar belan besan bewajah bhaasha bhajan bhandar bharna bhavishya bheegna
bheja bhej bhejna bhejo bhent bhikhari bhojan bhukamp bhulna bichauna biwi bojh boond brahman bujhna bulana
bulao bulaya burai buzurg chaandi chaar chadar chakkar chamak chamki chaukidar chidh chijen chillana chipak
chitthi chodo choona chori chuha chuna chunav chutney daam dafa dahej dahi dakan dant dar daraz dard darpan
darwaza daur dawat dena deewar deri dhaaga dhakka dharti dhokha dhona dhul dhundh dhundna didi dilchasp
dilana dimag dinbhar dopahar doosra dosh dugna duniyadari dulha dulhan ekta faltu fasana fayda fikar fikr
firse form fursat gaana gaay gaaliya gadbad galti gaon garmi garv gathri gehna gehra ghabrana ghaas ghatna
ghatiya ghazal ghee ghoos ghunghat ginti girna gobar god gol golgappe gupt gupshup guru haar haalat hairan
hairat halka hamare hansi hansna haq hatao hataye himmat hissa hoshiyar humare humein icchha idea ijazat
ijjat ilaka imaan imli inka inko insaan intezam isi iske isko ispe isse izzat jaadu jaage jaaiye jaanch
jaane jaate jaisa jaise jalana jalebi janamdin jangal jashn javaab jeena jeet jeetna jhanda jharna jhat
jhopdi jhoola jhukna jism jitna jodi jodna josh judna jurmana kaafi kaala kaantha kabaad kabootar kadam
kadwa kahin kaho kaisi kaleja kali kalam kamai kamaal kamar kami kamzor kanoon kapde karke karega karenge
karni karwana karza kasam kathin katna kauwa kavi kavita khaas khaansi khamosh khan khandan khasi kheti
khichdi khilana khinchna khojna khol khona khoobsurat khujli khula khushboo khushbu kiraya kiraaya kise kisi
kisne kitchan kitni koshish kshama kulfi kyuki laal ladai lagao laga lagbhag lagi laana lao lehsun lekar
likha likho lipatna lohri lota loot maaf maafi maalik maan maana mahal mahine maidan majboor majboori mangni
mangwana mantra marammat marna marzi mastar matka mauka maut meethi mehendi mela milega milte mirch misaal
mithai mohalla mol momo mooch moti mudda muft mulaqat mummy munafa murkh muskurana naam naata naashta naatak
nakal nakli namak namaste namkeen naram naseeb nashta nateeja navratri neeyat nikah nikal nikalna nikhar
nirash nishaan niyam nokri nuskha padhai padhna padosi pakad pakana pakoda paltan panchang panditji pankaj
parantu paratha parda pareshani pariksha parwah paseena patakha pathar pati patni pattal paudha pehchan
pehna pehnava pighal pinjra pitaji poochna pooja poori prarthana prem puja puraani purani pyaaz qatal raaj
raakh raaste raay rakhna rakho ramzan rangoli rasam rasta ratna rishte roko ronak rooh rootha rozana rukna
rukh saans saas sabak sabut sadi sajana saja salah salaah sambhal samosa sampark sanskar sapne sardar sarkar
sarkari sastha saudagar sauda sawaal sawal seedha seekh seekhna sehat sehna shaandar shaayad shabd shakkar
shanti sharbat shart shauk shayad shayari sheesha shikaar shubh sikka silai sikhao sirdard sitaara sochna
sooji sookha subha sujhav sukoon suna sunao susral swaad swagat taash tabiyat tabiyet taiyar taiyari takiya
talaaq talab tamasha tameez tandoor tankhwah tareef tareekh tarakki tasalli tauliya tay teekha tehzeeb
thaali thaila thakan thakna thehro thik tijori tohfa toofan tootna totka trikha tukda tumhe tyag udhaar udna
ulta umar upay upyog ustad utaro uthao uthna utna vaapas vakil vidaai vidhi vivah vrat vyapar wada waada
wajah wapis yaadein yani yatra yuddh zabardasti zaroor zaroori zid zinda zor zukaam
""".split()

# These have a capital letter, but are not people. Alone, they are not an address either.
OTHER_CAPITALS = """
Diwali Holi Eid Christmas Onam Pongal Navratri Dussehra Baisakhi Lohri Ganesh_Chaturthi Raksha_Bandhan
Durga_Puja Republic_Day Independence_Day Hindi English Tamil Telugu Marathi Bengali Gujarati Punjabi
Kannada Malayalam Urdu Sanskrit French German Spanish Python Java Excel Word PowerPoint Windows Android
Linux Chrome Google YouTube WhatsApp Instagram Facebook Telegram Netflix Amazon Flipkart Myntra Meesho
Zomato Swiggy Ola Uber Paytm PhonePe Jio Airtel Vodafone BSNL Reliance Tata_Motors Mahindra Maruti Hyundai
Honda Hero Bajaj_Finance LIC SBI HDFC_Bank ICICI_Bank Axis_Bank Infosys Wipro Samsung Apple Nokia Redmi
Lenovo Dell Sony Goa Manali Ooty Ladakh Kashmir Rishikesh Mathura Vrindavan Darjeeling Nainital Munnar
Hampi Alleppey Mahabaleshwar Kedarnath Tirupati Shirdi India Canada America Australia Germany Dubai
Singapore Nepal London Ganga Yamuna Himalaya Taj_Mahal Red_Fort India_Gate Gateway_of_India GST UPSC NEET JEE
CBSE IPL Olympics World_Cup Bollywood Ramayana Mahabharata Bhagavad_Gita Monday Tuesday Thursday Saturday
February April May July September November Indian_Railways Air_India IndiGo Post_Office Passport_Office
RTO Income_Tax EPFO Ayushman_Bharat PM_Kisan Aadhaar PAN KYC UPI NEFT IFSC
LinkedIn Gmail Outlook Zoom Google_Maps Google_Meet Google_Drive Photoshop Canva Figma GitHub Docker
Kubernetes MySQL Postgres MongoDB React Angular Django Flask JavaScript TypeScript HTML CSS JSON API SQL PDF
ChatGPT Alexa Siri Bluetooth Nykaa Ajio BigBasket Blinkit Zepto Croma DMart Tanishq Titan Lakme Dabur
Patanjali Haldiram Britannia Parle Amul Nestle Cadbury Maggi Pepsi Coca_Cola Bisleri Fevicol Godrej Havells
Voltas Whirlpool Philips_Mixer Bata Adidas Nike Puma Levis BookMyShow MakeMyTrip OYO RedBus IRCTC Rapido
Zerodha Groww Upstox Cred Unacademy Vedantu Coursera Udemy Naukri Indeed Creta Nexon Thar Scorpio Innova
Alto Activa Splendor Pulsar Royal_Enfield Shatabdi Vande_Bharat Duronto Metro OTP EMI SIP FD PPF NPS EPF ITR
TDS HRA CTC HR CEO CV IELTS TOEFL GRE GATE CAT SSC NDA IIT NIT AIIMS ICSE NCERT FIR RTI BHIM NACH CIBIL
Demat Sensex Nifty Netbanking Aadhaar_Card Ration_Card Voter_ID Driving_Licence Birth_Certificate
Makar_Sankranti Janmashtami Mahashivratri Karva_Chauth Bhai_Dooj Chhath_Puja Ugadi Vishu Bihu Muharram
Ramzan Buddha_Purnima Guru_Nanak_Jayanti Good_Friday Easter New_Year Valentines_Day Womens_Day Teachers_Day
Childrens_Day Black_Friday Ajanta_Ellora Golden_Temple Charminar Qutub_Minar Victoria_Memorial Marine_Drive
Meenakshi_Temple Sun_Temple Kanyakumari Rameswaram Pondicherry Coorg Kodaikanal Mount_Abu Khajuraho
Ranthambore Kaziranga Andaman Lakshadweep Sikkim Kerala_Backwaters Himachal Bhutan Thailand Malaysia Japan
China Korea France Italy Spain Brazil Mexico Russia Europe Africa Asia Paris Tokyo Sydney Toronto
Marathi_Film Bhojpuri Konkani Odia Assamese Sindhi Nepali Arabic Chinese Japanese Korean Cricket Kabaddi
Badminton Chess Hockey Football Yoga Ayurveda Vastu Biryani Dosa Idli Vada_Pav Pav_Bhaji Gulab_Jamun
Rasgulla Paneer Khichdi Upma Poha Dhokla Momos Pizza Burger Maths Physics Chemistry Biology History
Geography Economics Science Commerce Class_Ten Semester Chapter Section Table Figure Annexure Schedule
Clause Version Update Meeting Agenda Subject Reference Invoice Total Discount Delivery Pickup Refund
Warranty Address Mobile Email Date Place Signature Name Father Mother Husband Wife Monday_Morning
Sunday_Evening Dear_Sir Dear_Madam Thank_You Best_Wishes Happy_Birthday
Sri_Lanka Bangladesh Pakistan Indonesia Vietnam Turkey Egypt Kenya Nigeria South_Africa New_Zealand
Switzerland Sweden Norway Denmark Finland Poland Portugal Greece Ireland Scotland Netherlands Belgium
Austria Qatar Kuwait Oman Bahrain Saudi_Arabia Abu_Dhabi Sharjah Doha Muscat Riyadh Kathmandu Colombo Dhaka
Bangkok Bali Hong_Kong Beijing Shanghai Seoul Berlin Munich Frankfurt Rome Milan Madrid Barcelona Amsterdam
Vienna Zurich Geneva Moscow New_York Chicago Boston Seattle Texas California Florida Melbourne Perth
Auckland Vancouver Montreal Manchester Birmingham Oxford Cambridge Mercury Venus Mars Jupiter Saturn Hindu
Muslim Sikh Christian Jain Buddhist Indian American British Ph_D MBBS B_Tech M_Sc BA MBA RTGS IMPS JWT SSID
WiFi HTTP HTTPS SSH AWS Azure Firebase Redis Nginx Ubuntu Bearer Authorization Payslip India_Post
""".split()

# People put these around a name. They are not private.
BEFORE_NAMES = """
Mr Mrs Ms Dr Shri Smt mr mrs sir uncle dost Late_Shri Adv Prof Professor Sri Kumari Er CA Captain Major
Justice Judge Sister Pandit Baba Miss master doctor
""".split()
AFTER_NAMES = """
ji sir madam bhai aunty uncle didi bhaiya khala chacha paaji anna akka beta mam bhabhi mausi mausa mama mami
bua phupha dada dadi nana nani jija aapa khalu amma appa garu babu sahab saab chachi uncleji aunty_ji sir_ji
""".split()

# For patterns such as "my {relation} {name}", in English and in Hinglish.
RELATIONS = """
sister brother father mother son daughter wife husband uncle aunt cousin nephew niece grandfather
grandmother friend roommate boss manager colleague teammate client customer supplier landlord tenant
neighbour teacher tutor coach student driver cook maid gardener plumber electrician carpenter tailor doctor
dentist nurse lawyer accountant agent broker
""".split()
RISHTE = """
mere_bhai meri_behen mere_dost meri_saheli mere_chacha meri_chachi mere_mama meri_mausi mere_dada meri_nani
mere_papa meri_maa mere_pati meri_patni mere_bete meri_beti mere_padosi mere_malik mere_boss hamare_sir
hamari_madam hamare_driver hamari_kaamwali hamare_doctor mere_kirayedar mere_sasur meri_saas mere_jija
meri_bhabhi mere_ustad
""".split()
