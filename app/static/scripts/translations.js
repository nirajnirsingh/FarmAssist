// ============================================================
// translations.js — Multi-Language Support (English / Hindi)
// ============================================================

const translations = {
  en: {
    // Navbar
    "nav-home": "Home",
    "nav-crop": "Crop",
    "nav-fertilizer": "Fertilizer",
    "nav-disease": "Disease",

    // Crop page
    "crop-heading": "Find out the most suitable crop to grow in your farm",
    "label-nitrogen": "Nitrogen",
    "label-phosphorous": "Phosphorous",
    "label-potassium": "Potassium",
    "label-ph": "pH Level",
    "label-rainfall": "Rainfall (in mm)",
    "label-state": "State",
    "label-city": "City",
    "btn-predict": "Predict",
    "weather-title": "Current Weather",
    "weather-loading": "Select a city to see weather forecast...",

    // Crop result page
    "result-heading": "Recommended Crop",
    "result-you-should-grow": "You should grow",
    "result-in-your-farm": "in your farm!",
    "price-card-title": "Market Price Estimate",
    "price-range": "Price Range",
    "best-season": "Best Selling Season",
    "profit-margin": "Profit Margin",
    "per-unit": "per Quintal",

    // Index page
    "index-tagline": "Get informed decisions about your farming strategy.",
    "index-questions": "Here are some questions we'll answer",
    "index-q1": "1. What crop to plant here?",
    "index-q2": "2. What fertilizer to use?",
    "index-q3": "3. Which disease do your crop have?",
    "index-q4": "4. How to cure the disease?",
    "index-about": "About Us",
    "index-services": "Our Services",
    "index-crop-title": "Crop",
    "index-crop-desc": "Recommendation about the type of crops to be cultivated which is best suited for the respective conditions",
    "index-fertilizer-title": "Fertilizer",
    "index-fertilizer-desc": "Recommendation about the type of fertilizer best suited for the particular soil and the recommended crop",
    "index-disease-title": "Crop Disease",
    "index-disease-desc": "Predicting the name and causes of crop disease and suggestions to cure it",
  },
  hi: {
    // Navbar
    "nav-home": "होम",
    "nav-crop": "फसल",
    "nav-fertilizer": "उर्वरक",
    "nav-disease": "रोग",

    // Crop page
    "crop-heading": "अपने खेत के लिए सबसे उपयुक्त फसल खोजें",
    "label-nitrogen": "नाइट्रोजन",
    "label-phosphorous": "फास्फोरस",
    "label-potassium": "पोटेशियम",
    "label-ph": "pH स्तर",
    "label-rainfall": "वर्षा (मिमी में)",
    "label-state": "राज्य",
    "label-city": "शहर",
    "btn-predict": "अनुमान लगाएं",
    "weather-title": "वर्तमान मौसम",
    "weather-loading": "मौसम पूर्वानुमान देखने के लिए शहर चुनें...",

    // Crop result page
    "result-heading": "अनुशंसित फसल",
    "result-you-should-grow": "आपको उगाना चाहिए",
    "result-in-your-farm": "अपने खेत में!",
    "price-card-title": "बाज़ार मूल्य अनुमान",
    "price-range": "मूल्य सीमा",
    "best-season": "बेस्ट बिक्री सीज़न",
    "profit-margin": "लाभ मार्जिन",
    "per-unit": "प्रति क्विंटल",

    // Index page
    "index-tagline": "अपनी खेती की रणनीति के बारे में सूचित निर्णय लें।",
    "index-questions": "हम इन सवालों के जवाब देंगे",
    "index-q1": "1. यहाँ कौन सी फसल लगाएं?",
    "index-q2": "2. कौन सा उर्वरक इस्तेमाल करें?",
    "index-q3": "3. आपकी फसल में कौन सा रोग है?",
    "index-q4": "4. रोग का इलाज कैसे करें?",
    "index-about": "हमारे बारे में",
    "index-services": "हमारी सेवाएं",
    "index-crop-title": "फसल",
    "index-crop-desc": "उचित परिस्थितियों के लिए सबसे उपयुक्त फसलों की सिफारिश",
    "index-fertilizer-title": "उर्वरक",
    "index-fertilizer-desc": "विशेष मिट्टी और अनुशंसित फसल के लिए सबसे उपयुक्त उर्वरक की सिफारिश",
    "index-disease-title": "फसल रोग",
    "index-disease-desc": "फसल रोग का नाम, कारण और उपचार के सुझाव",
  }
};

let currentLang = "en";

function switchLanguage() {
  currentLang = currentLang === "en" ? "hi" : "en";
  applyTranslations(currentLang);
  localStorage.setItem("cropcare_lang", currentLang);

  const btn = document.getElementById("lang-toggle-btn");
  if (btn) {
    btn.innerHTML = currentLang === "en" ? "🌐 हिं" : "🌐 EN";
  }
}

function applyTranslations(lang) {
  const dict = translations[lang];
  document.querySelectorAll("[data-key]").forEach(el => {
    const key = el.getAttribute("data-key");
    if (dict[key]) {
      el.textContent = dict[key];
    }
  });
}

// On page load, restore saved language preference
document.addEventListener("DOMContentLoaded", function () {
  const saved = localStorage.getItem("cropcare_lang");
  if (saved && saved !== "en") {
    currentLang = saved;
    applyTranslations(currentLang);
    const btn = document.getElementById("lang-toggle-btn");
    if (btn) btn.innerHTML = "🌐 EN";
  }
});
