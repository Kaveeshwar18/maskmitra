"""Made-up building blocks for the practice sentences. Common names and places, no real person."""

FIRST_NAMES = """
Aarav Aditi Aditya Akash Akshay Amit Amita Amrita Ananya Anil Anita Anjali Ankit Ankita Anushka Arjun
Arnav Aryan Ashok Ashwin Ayesha Bhavna Bharat Chetan Chitra Deepa Deepak Deepika Devika Dhruv Dinesh
Divya Ekta Farhan Fatima Gaurav Gayatri Geeta Girish Gopal Harish Harsh Hema Imran Indira Irfan Ishaan
Ishita Jagdish Jaya Jyotsna Kabir Kajal Kalpana Karan Kavita Kavya Kishore Komal Krishna Lakshmi Lalit
Lata Leela Madhav Madhuri Mahesh Manish Manoj Meena Meera Mohan Mohit Mukesh Nandini Naresh Naveen Neha
Nikhil Nisha Nitin Pallavi Pankaj Parth Pooja Prakash Pranav Prashant Pratik Preeti Priya Priyanka Rahul
Raj Rajesh Raju Rakesh Ramesh Rani Ravi Rekha Rishi Ritu Rohan Rohit Sachin Sakshi Salman Sameer Sandeep
Sangeeta Sanjay Sarita Satish Seema Shabana Shalini Shankar Sharad Shikha Shilpa Shivam Shreya Shruti
Shubham Simran Sneha Sonal Sonia Sudha Sumit Sunil Sunita Suresh Swati Tanvi Tarun Tejas Umesh Usha
Vandana Varun Vidya Vijay Vikas Vikram Vinay Vineet Vinod Vishal Vivek Yash Yogesh Zoya Zubair
Aishwarya Anandhi Arunachalam Balaji Chandrasekhar Dhanalakshmi Ezhil Ganesan Hariharan Ilango Jayanthi
Kannan Karthik Kavin Kousalya Malarvizhi Manikandan Muthu Nagarajan Padmavathi Parthiban Raghunath
Revathi Saravanan Selvi Senthil Sivakumar Srinivas Subramanian Sudharsan Thamarai Vasanth Venkatesh
Vignesh Yamini Aparna Arindam Bidisha Debashish Indranil Moumita Partha Payel Rituparna Sayantan
Shubhankar Soumya Sourav Subhash Tapas Tithi Baljeet Gurpreet Harjot Harpreet Jaspreet Kulwinder
Manpreet Navjot Parminder Rajinder Sukhdeep Tejinder Bhalchandra Dnyaneshwar Mrunal Prajakta Rutuja
Sayali Shripad Tukaram Vaishnavi Bhavesh Dhaval Hetal Jignesh Kinjal Mehul Nilesh Parul Urvashi
Abdul Aamir Bilal Faizan Hina Javed Mehreen Nasreen Parveen Rizwan Rukhsar Sana Shahid Tabassum Yusuf
Anthony Benny Cyril Jincy Lijo Merlin Nirmala Rosamma Shaji Sherin Tessy Vineeth Lalthanmawia Bhupen
Hemanta Jahnavi Nabajyoti Pranjal Tomba Ibemhal Chimme Lobsang Tenzin Tsering
""".split()

LAST_NAMES = """
Agarwal Ahluwalia Ahuja Arora Bajaj Bansal Bhardwaj Bhatia Bhatt Chauhan Chawla Chopra Dubey Dwivedi Garg
Goel Goyal Gupta Jain Jha Joshi Kapoor Kashyap Khanna Khurana Kohli Kumar Kushwaha Malhotra Maurya Mehra
Mehrotra Mishra Mittal Nagpal Oberoi Pandey Pathak Rastogi Rawat Saxena Sethi Shah Sharma Shukla Singh
Singhal Soni Srivastava Tandon Tiwari Tripathi Trivedi Tyagi Upadhyay Vaish Verma Vohra Yadav Bose Biswas
Chakraborty Chatterjee Das Datta Dasgupta Ganguly Ghosh Majumdar Mitra Mukherjee Nandi Pal Roy Saha
Sarkar Sen Sengupta Bhosale Chavan Deshmukh Deshpande Gaikwad Gokhale Jadhav Kadam Kale Kulkarni More
Patil Pawar Phadke Sawant Shinde Thorat Wagh Barot Desai Gandhi Modi Panchal Parekh Parmar Patel Rathod
Solanki Thakkar Vaghela Acharya Bhat Gowda Hegde Iyengar Iyer Kamath Menon Murthy Nair Naidu Nambiar
Pillai Prabhu Raman Rao Reddy Shenoy Shetty Varma Chowdhury Kurian Mathew Thomas Varghese Ansari Khan
Mirza Pathan Qureshi Sayyed Shaikh Siddiqui Ahluwal Bedi Brar Dhillon Gill Grewal Kaur Sandhu Sidhu
Barua Bora Gogoi Kalita Saikia Lepcha Lyngdoh Sangma Bhutia Oraon Munda Soren Meena Rathore Shekhawat
""".split()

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
""".strip().splitlines()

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
""".split()

# People put these around a name. They are not private.
BEFORE_NAMES = "Mr Mrs Ms Dr Shri Smt mr mrs sir uncle dost Late_Shri Adv Prof".split()
AFTER_NAMES = "ji sir madam bhai aunty uncle didi bhaiya khala chacha paaji anna akka beta mam".split()
