import dotenv from "dotenv";
dotenv.config();

console.log("TOMTOM_API_KEY is", process.env.TOMTOM_API_KEY ? "set" : "missing");
