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
const virtualBudget = 1000000;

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

const week = 7 * 86400000;
const startTime = Date.UTC(2026, 10, 1, 10);
const sampleInfo = {
  headphones: {brand: "Forma", mrp: 349900, other: [269900, 269900, 254900, 259900, 249900, 239900]},
  mug: {brand: "Umber", mrp: 45000, other: [32500, 35000, 31000, 32000, 30500, 31500]},
  tote: {brand: "Fold", mrp: 120000, other: [94000, 93000, 87000, 91500, 84000, 82500]},
  camera: {brand: "Lumen", mrp: 499900, other: [419900, 409900, 415000, 389900, 385000, 395000]},
};

function makeListings() {
  return products.flatMap(({id, seller, prices, ...product}) => {
    const {brand, mrp, other} = sampleInfo[id];
    function listing(key, store, values, hour) {
      const points = values.map((price, i) => ({
        time: startTime + i * week + hour * 3600000,
        price, mrp, stock: "in_stock", source: "Sample",
      }));
      const host = store.toLowerCase().replaceAll(" ", "-");
      return {...product, id: key, productId: id, brand, seller: store, points,
        url: `https://${host}.example/${id}`};
    }
    const stores = [listing(id, seller, prices, 0), listing(`${id}-2`, "North Lane", other, -2)];
    if (id === "mug") stores.push(listing("mug-3", "Studio Oak", [], 0));
    return stores;
  });
}

function lookup(listings, input) {
  // The fictional hosts have a fixed HTTPS path. Never follow a pasted URL.
  const path = input.trim().split(/[?#]/)[0].replace(/\/$/, "");
  return listings.find(item => item.url === path);
}

function windowPoints(points, days) {
  if (!days || !points.length) return points;
  const cutoff = points.at(-1).time - days * 86400000;
  return points.filter(point => point.time >= cutoff);
}

function analyse(points) {
  if (!points.length) return null;
  const values = points.map(p => p.price);
  const {price: current, mrp} = points.at(-1);
  const previous = values.at(-2);
  const mean = values.reduce((sum, value) => sum + value, 0) / values.length;
  const variance = values.reduce((sum, value) => sum + (value - mean) ** 2, 0) / values.length;
  const min = Math.min(...values);
  const difference = mean ? (current - mean) / mean * 100 : null;
  let verdict = "Insufficient history";
  if (points.length >= 5 && difference !== null) {
    if (current <= min * 1.02) verdict = "Near recorded low";
    else if (Math.abs(difference) <= 5) verdict = "Near historical average";
    else verdict = difference > 0 ? "Above historical average" : "Below historical average";
  }
  return {
    min, max: Math.max(...values), mean, current, verdict, difference,
    change: previous === undefined ? null : current - previous,
    percent: previous ? (current - previous) / previous * 100 : null,
    volatility: values.length > 1 && mean ? Math.sqrt(variance) / mean * 100 : null,
    discount: mrp ? (mrp - current) / mrp * 100 : null,
  };
}

if (typeof module !== "undefined") {
  module.exports = { products, dates, parsePaise, position, makeListings, lookup, windowPoints, analyse };
}
