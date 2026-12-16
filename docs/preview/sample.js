"use strict";

// The prototype only models one browser visit. All products and prices are fictional.
// Prices are integer INR paise. Observations are weekly from 1 Nov to 6 Dec.
const products = [
  { id: "headphones", name: "Studio headphones", variant: "Ivory · Over-ear", category: "Audio",
    seller: "Echo Room", prices: [289900, 259900, 259900, 269900, 249900, 229900] },
  { id: "mug", name: "Speckled mug", variant: "Terracotta · 350 ml", category: "Home",
    seller: "Clay House", prices: [35000, 34000, 36000, 32900, 31900, 30000] },
  { id: "tote", name: "Market tote", variant: "Oxblood · 16 L", category: "Bags",
    seller: "Field Goods", prices: [95000, 87500, 84900, 89900, 89900, 85000] },
  { id: "camera", name: "Pocket camera", variant: "Black · 35 mm", category: "Cameras",
    seller: "Still Studio", prices: [420000, 429900, 419900, 399900, 409900, 389900] },
];

const dates = ["1 Nov", "8 Nov", "15 Nov", "22 Nov", "29 Nov", "6 Dec", "13 Dec"];
const demoBudget = 1000000;

function parsePaise(value) {
  const match = /^(\d{1,7})(?:\.(\d{1,2}))?$/.exec(value.trim());
  if (!match) return null;
  return Number(match[1]) * 100 + Number((match[2] || "").padEnd(2, "0"));
}

function position(allocated, price) {
  return {
    shortfall: Math.max(price - allocated, 0),
    remainder: Math.max(allocated - price, 0),
  };
}

if (typeof module !== "undefined") {
  module.exports = { products, dates, parsePaise, position };
}
