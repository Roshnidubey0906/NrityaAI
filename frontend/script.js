
const $ = id => document.getElementById(id);

let latestResult = null;
let cameraStream = null;

const dances = {
Bharatanatyam: {
origin:"Tamil Nadu",
history:"An ancient classical tradition shaped by temple and court performance.",
culture:"Known for geometric movements, expressive storytelling and hand gestures.",
costume:"Pleated silk costume with a fan-shaped front panel.",
jewellery:"Temple jewellery, head ornaments, earrings and ankle bells.",
music:"Carnatic music.",
instruments:"Mridangam, violin, flute, veena and nattuvangam.",
artists:"Rukmini Devi Arundale, Balasaraswati and Alarmel Valli.",
facts:"Combines nritta, nritya and natya."
},
Kathak: {
origin:"Uttar Pradesh and North India",
history:"Developed through storytelling traditions and royal court performances.",
culture:"Known for spins, intricate footwork and rhythmic patterns.",
costume:"Anarkali, lehenga-choli or angarkha styles.",
jewellery:"Traditional ornaments and ankle bells.",
music:"Hindustani music.",
instruments:"Tabla, sarangi, harmonium and sitar.",
artists:"Birju Maharaj, Sitara Devi and Shovana Narayan.",
facts:"The name is associated with the word kathakar, meaning storyteller."
},
Kathakali: {
origin:"Kerala",
history:"A traditional dance-drama developed in Kerala.",
culture:"Known for elaborate makeup, expressive gestures and epic storytelling.",
costume:"Layered skirts, structured jackets and elaborate headgear.",
jewellery:"Large decorative ornaments.",
music:"Sopana-influenced performance music.",
instruments:"Chenda, maddalam and chengila.",
artists:"Kalamandalam Gopi and Kalamandalam Ramankutty Nair.",
facts:"Traditional makeup colours represent different character types."
},
Kuchipudi: {
origin:"Andhra Pradesh",
history:"A dance-drama tradition associated with Kuchipudi village.",
culture:"Combines graceful movement, expression and rhythmic passages.",
costume:"Silk costume with pleated fan.",
jewellery:"Traditional dance jewellery and ankle bells.",
music:"Carnatic music.",
instruments:"Mridangam, violin, flute and veena.",
artists:"Vempati Chinna Satyam and Raja and Radha Reddy.",
facts:"Some performances include dancing on a brass plate."
},
Odissi: {
origin:"Odisha",
history:"Rooted in Odisha's temple and performance traditions.",
culture:"Known for tribhangi, fluid torso movement and sculptural poses.",
costume:"Sambalpuri or Bomkai silk.",
jewellery:"Traditional silver filigree jewellery.",
music:"Odissi music.",
instruments:"Mardala, flute, violin and manjira.",
artists:"Kelucharan Mohapatra and Sanjukta Panigrahi.",
facts:"Tribhangi creates three bends in the body."
},
Sattriya: {
origin:"Assam",
history:"Developed in the Vaishnavite satras of Assam.",
culture:"A devotional tradition combining dance, music and storytelling.",
costume:"Traditional Assamese silk, including pat and muga textiles.",
jewellery:"Traditional Assamese ornaments.",
music:"Borgeet and devotional compositions.",
instruments:"Khol, taal and flute.",
artists:"Jatin Goswami and Indira P. P. Bora.",
facts:"Recognised as a classical dance by the Sangeet Natak Akademi in 2000."
},
Manipuri: {
origin:"Manipur",
history:"Developed within Manipur's Vaishnavite cultural environment.",
culture:"Known for soft movements and Radha-Krishna themes.",
costume:"Cylindrical potloi skirt and translucent veil.",
jewellery:"Delicate traditional ornaments.",
music:"Manipuri devotional music.",
instruments:"Pung, kartal, flute and pena.",
artists:"Guru Bipin Singh and the Jhaveri Sisters.",
facts:"Pung cholom combines drumming with energetic movement."
},
Mohiniyattam: {
origin:"Kerala",
history:"A graceful solo dance tradition associated with Kerala.",
culture:"Known for gentle swaying movements and subtle expressions.",
costume:"Off-white kasavu attire with a gold border.",
jewellery:"Gold ornaments and jasmine-adorned hair.",
music:"Carnatic and regional sopana influences.",
instruments:"Mridangam, edakka, veena and flute.",
artists:"Kalamandalam Kalyanikutty Amma and Kanak Rele.",
facts:"The name is often interpreted as the dance of the enchantress."
},
Chhau: {
origin:"Odisha, Jharkhand and West Bengal",
history:"A martial, folk and theatrical dance tradition.",
culture:"Combines vigorous movement, martial techniques and storytelling.",
costume:"Regional costumes, sometimes including elaborate masks.",
jewellery:"Decorative ornaments and costume accessories.",
music:"Percussion-led regional music.",
instruments:"Dhol, dhamsa, shehnai and mohuri.",
artists:"Seraikella, Purulia and Mayurbhanj Chhau tradition bearers.",
facts:"Its three prominent styles are Seraikella, Purulia and Mayurbhanj."
}
};

function showPage(id) {
 document.querySelectorAll(".page").forEach(p =>
   p.classList.toggle("active",p.id===id)
 );
 document.querySelectorAll(".sidebar nav a").forEach(a =>
   a.classList.toggle("active",a.dataset.page===id)
 );
 $("pageName").textContent =
   document.querySelector(`[data-page="${id}"]`)?.textContent || id;
 $("sidebar").classList.remove("open");

 if(id==="history") renderHistory();
 if(id==="report") updateReport();
 if(id==="profile") renderProfile($("danceSelect").value);
 window.scrollTo(0,0);
}

document.querySelectorAll("[data-page]").forEach(link=>{
 link.addEventListener("click",e=>{
   e.preventDefault();
   showPage(link.dataset.page);
 });
});

$("menuBtn").onclick=()=> $("sidebar").classList.toggle("open");

// DANCE PROFILES

function renderProfile(name) {
 const d=dances[name];
 if(!d)return;

 $("profileDetails").innerHTML=`
 <h2>${name}</h2>
 <p><b>Origin:</b> ${d.origin}</p>
 <div class="profile-details">
 ${Object.entries(d).filter(([k])=>k!=="origin").map(([key,value])=>`
 <div class="fact">
 <b>${key.toUpperCase()}</b>
 <p>${value}</p>
 </div>`).join("")}
 </div>`;
}

$("danceSelect").innerHTML=Object.keys(dances)
 .map(n=>`<option value="${n}">${n}</option>`).join("");

$("danceSelect").onchange=e=>renderProfile(e.target.value);
renderProfile("Bharatanatyam");

// EXPLORE DANCES

$("danceGrid").innerHTML=Object.entries(dances).map(([name,d],i)=>`
 <div class="dance-card" onclick="openDance('${name}')">
 <span class="eyebrow">CLASSICAL FORM 0${i+1}</span>
 <h3>${name}</h3>
 <p>${d.origin}</p>
 <p>View complete profile →</p>
 </div>
`).join("");

function openDance(name) {
 $("danceSelect").value=name;
 renderProfile(name);
 showPage("profile");
}

// IMAGE UPLOAD AND PREVIEW

$("danceImage").onchange=e=>{
 const file=e.target.files[0];
 if(!file)return;

 if(file.size>12*1024*1024) {
   alert("Please select an image smaller than 12 MB.");
   e.target.value="";
   return;
 }

 $("preview").src=URL.createObjectURL(file);
 $("preview").hidden=false;
 $("previewText").hidden=true;
 $("predictBtn").disabled=false;
 $("predictStatus").textContent="Image ready for analysis.";
};

// DEMO PREDICTION
// Replace this section with your actual model API.

$("predictBtn").onclick=()=>{
 if(!$("danceImage").files[0])return;

 const prediction="Bharatanatyam";
 const confidence=94.2;

 latestResult={dance:prediction,confidence:confidence};

 $("danceName").textContent=prediction;
 $("confidence").textContent=confidence+"%";
 $("confidenceBar").style.width=confidence+"%";
 $("predictionNote").textContent=
 "DEMO RESULT: Connect your trained model for real prediction.";

 $("result").hidden=false;
 $("predictStatus").textContent="Demo prediction completed.";

 saveHistory("Recognition",prediction+" - "+confidence+"%");
 updateReport();
};
'''
// POSE IMAGE

$("poseImage").onchange=e=>{
 const file=e.target.files[0];
 if(!file)return;

 $("posePreview").src=URL.createObjectURL(file);
 $("posePreview").hidden=false;
};

// LIVE CAMERA

$("startCamera").onclick=async()=>{
 try{
   cameraStream=await navigator.mediaDevices.getUserMedia({
     video:true,
     audio:false
   });
   $("camera").srcObject=cameraStream;
 }catch(error){
   alert("Camera permission unavailable. Use HTTPS or localhost.");
 }
};

$("stopCamera").onclick=()=>{
 if(cameraStream){
   cameraStream.getTracks().forEach(track=>track.stop());
   cameraStream=null;
   $("camera").srcObject=null;
 }
};

// QUIZ

const questions=[
 {
 q:"Which dance originated in Tamil Nadu?",
 o:["Kathak","Bharatanatyam","Odissi","Sattriya"],
 a:1,
 why:"Bharatanatyam is associated with Tamil Nadu."
 },
 {
 q:"Which dance is known for Tribhangi?",
 o:["Odissi","Kathakali","Manipuri","Chhau"],
 a:0,
 why:"Odissi is known for the Tribhangi posture."
 },
 {
 q:"Sattriya originated in which state?",
 o:["Kerala","Assam","Odisha","Manipur"],
 a:1,
 why:"Sattriya originated in Assam."
 },
 {
 q:"Which dance is famous for elaborate makeup?",
 o:["Mohiniyattam","Kathak","Kathakali","Kuchipudi"],
 a:2,
 why:"Kathakali is famous for elaborate makeup."
 },
 {
 q:"Which instrument is associated with Pung Cholom?",
 o:["Pung","Veena","Mardala","Sarangi"],
 a:0,
 why:"Pung is the drum used in Pung Cholom."
 }
];

let qIndex=0,score=0,answered=false;

function renderQuiz(){
 const q=questions[qIndex];
 answered=false;

 $("questionCount").textContent=
 `QUESTION ${qIndex+1} OF ${questions.length}`;

 $("question").textContent=q.q;
 $("quizFeedback").textContent="";
 $("nextQuestion").disabled=true;

 $("options").innerHTML=q.o.map((option,i)=>`
 <button class="quiz-option" onclick="answerQuiz(${i})">
 ${option}
 </button>`).join("");
}

function answerQuiz(i){
 if(answered)return;
 answered=true;

 const q=questions[qIndex];
 const buttons=document.querySelectorAll(".quiz-option");

 if(i===q.a){
   score++;
   buttons[i].classList.add("correct");
   $("quizFeedback").textContent="Correct! "+q.why;
 }else{
   buttons[i].classList.add("wrong");
   buttons[q.a].classList.add("correct");
   $("quizFeedback").textContent="Incorrect. "+q.why;
 }

 $("nextQuestion").disabled=false;
}

$("nextQuestion").onclick=()=>{
 if(!answered)return;

 qIndex++;

 if(qIndex<questions.length){
   renderQuiz();
 }else{
   $("questionCount").textContent="QUIZ COMPLETED";
   $("question").textContent=`Your Score: ${score}/${questions.length}`;
   $("options").innerHTML="";
   $("quizFeedback").textContent="Keep learning and try again!";
   $("nextQuestion").textContent="Try Again";

   saveHistory("Quiz",score+"/"+questions.length);
   $("nextQuestion").onclick=()=>{
     qIndex=0;
     score=0;
     $("nextQuestion").textContent="Next Question →";
     $("nextQuestion").onclick=nextQuiz;
     renderQuiz();
   };
 }
};

function nextQuiz(){
 if(!answered)return;
 qIndex++;
 if(qIndex<questions.length)renderQuiz();
};

renderQuiz();

// LEARNING HISTORY

function getHistory(){
 return JSON.parse(localStorage.getItem("nrityaHistory")||"[]");
}

function saveHistory(type,detail){
 const history=getHistory();
 history.unshift({
   type,
   detail,
   date:new Date().toLocaleString()
 });
 localStorage.setItem(
   "nrityaHistory",
   JSON.stringify(history.slice(0,50))
 );
}

function renderHistory(){
 const history=getHistory();

 $("historyList").innerHTML=history.length
 ?history.map(item=>`
 <div class="history-item">
 <b>${item.type}</b>
 <p>${item.detail}</p>
 <small>${item.date}</small>
 </div>`).join("")
 :"<p>No learning activities yet.</p>";
}

$("clearHistory").onclick=()=>{
 localStorage.removeItem("nrityaHistory");
 renderHistory();
};

// REPORT PDF

function updateReport(){
 $("reportSummary").textContent=latestResult
 ?`Prediction: ${latestResult.dance} | Confidence: ${latestResult.confidence}%`
 :"No recognition completed yet.";
}

$("downloadReport").onclick=()=>{
 if(!latestResult){
   alert("Complete dance recognition first.");
   return;
 }

 const d=dances[latestResult.dance];

 const report=`
 NRITYAAI - DANCE ANALYSIS REPORT

 Prediction: ${latestResult.dance}
 Confidence: ${latestResult.confidence}%

 Origin: ${d.origin}
 History: ${d.history}
 Culture: ${d.culture}
 Costume: ${d.costume}
 Jewellery: ${d.jewellery}
 Music: ${d.music}
 Instruments: ${d.instruments}
 Famous Artists: ${d.artists}
 Interesting Facts: ${d.facts}
 `;

 const win=window.open("","_blank");
 win.document.write(`
 <html><head><title>NrityaAI Report</title>
 <style>
 body{font-family:Arial;padding:35px;line-height:1.8;color:#354b3d}
 h1{color:#354b3d}
 </style></head>
 <body><h1>NrityaAI Report</h1>
 <pre style="white-space:pre-wrap">${report}</pre>
 <button onclick="window.print()">Print / Save as PDF</button>
 </body></html>
 `);
 win.document.close();
};
