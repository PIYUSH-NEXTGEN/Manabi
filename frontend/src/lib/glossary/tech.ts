import { GLOSSARY, type GlossaryCategory, type GlossaryEntry } from "./index";

const RAW_DESCRIPTIONS: Record<string, string> = {
  "3dmol":
    "A JavaScript library for viewing and interacting with 3D molecular structures in the browser.",
  astronomy: "The study of stars, planets, and other objects beyond Earth.",
  audio: "Sound data or playback handled by the project.",
  benchmarking:
    "Measuring a system's speed or quality against a repeatable baseline.",
  bullmq: "A Node.js library for running background jobs with Redis-backed queues.",
  caching: "Storing frequently used data so later requests can be served faster.",
  celery:
    "A Python library for running background tasks outside the main web request.",
  charts: "Visual representations of data such as line, bar, or pie charts.",
  cli: "A command-line interface for running the tool from a terminal.",
  "cloudflare-pages":
    "Cloudflare's platform for hosting static and full-stack web apps.",
  "connection-scan": "Checking which network connections or ports are reachable.",
  "csv-import": "Reading and loading data from comma-separated value files.",
  "developer-tools":
    "Software that helps developers build, test, or debug other software.",
  dexie: "A wrapper around IndexedDB that makes browser database access easier.",
  docker:
    "A tool for packaging an application and its dependencies into portable containers.",
  documentation:
    "Written guidance that explains how the project works and how to use it.",
  fastify: "A fast, low-overhead web framework for Node.js.",
  "game-ai":
    "Algorithms that let a game's computer-controlled characters make decisions.",
  git: "A version control system that tracks changes to source code over time.",
  "git-internals":
    "The low-level objects and references Git uses to store history.",
  "github-api":
    "GitHub's HTTP interface for reading repositories, issues, and other data.",
  gnps: "The Global Natural Products Social molecular networking database and tools.",
  grafana: "A dashboard tool for visualizing metrics and logs.",
  "graph-analytics": "Analyzing relationships and patterns in graph-structured data.",
  "graph-visualization":
    "Drawing nodes and edges so graph data can be explored visually.",
  "gtfs-realtime":
    "A standard feed format for live public-transit arrival and vehicle updates.",
  "json-schema": "A standard way to describe and validate the shape of JSON data.",
  "jwt-auth":
    "Authentication that uses signed JSON Web Tokens to identify users.",
  k6: "A load-testing tool for simulating many users against a service.",
  leaflet: "An open-source JavaScript library for interactive maps.",
  librosa: "A Python library for analyzing and processing audio.",
  "llm-agents":
    "AI systems that use a language model to plan and take actions with tools.",
  "local-llm":
    "A language model that runs on the user's own machine instead of a remote service.",
  localstorage:
    "A browser API for storing small amounts of key-value data persistently.",
  maplibre: "An open-source library for rendering interactive vector maps.",
  "maplibre-gl":
    "MapLibre's WebGL renderer for smooth, interactive map displays.",
  "media-recorder":
    "A browser API for recording audio and video from media streams.",
  mediastream: "A browser object that represents a live audio or video stream.",
  mobile: "Designed for or running on phones and tablets.",
  "nasa-gibs": "NASA's Global Imagery Browse Services for satellite imagery.",
  node: "A JavaScript runtime that runs code outside the browser.",
  "numerical-pde":
    "Solving partial differential equations with numerical approximations.",
  "optimistic-concurrency":
    "Updating data only if it has not changed since it was read.",
  payments: "Handling money transfers, checkout, or billing flows.",
  pdfplumber: "A Python library for extracting text and tables from PDF files.",
  physics: "Simulating or reasoning about physical laws and motion.",
  pillow: "A Python library for opening, editing, and saving images.",
  playwright:
    "A browser automation tool for end-to-end testing and scraping.",
  presidio:
    "Microsoft's library for detecting and anonymizing sensitive data such as PII.",
  privacy: "Protecting personal data from unauthorized access or exposure.",
  prometheus:
    "A monitoring system that collects and queries time-series metrics.",
  "prompt-injection":
    "An attack where untrusted text tricks a language model into ignoring its instructions.",
  pysindy: "A Python library for discovering governing equations from data.",
  python:
    "A popular general-purpose programming language with strong data and web libraries.",
  "python-chess": "A Python library for representing and analyzing chess games.",
  "qr-generation": "Creating scannable QR codes that encode data.",
  "qr-scanning": "Reading and decoding QR codes from a camera or image.",
  "rdkit-js":
    "A JavaScript build of RDKit for cheminformatics in the browser.",
  "react-three-fiber": "A React renderer for building 3D scenes with Three.js.",
  recharts: "A React charting library built on composable SVG components.",
  redis: "An in-memory data store often used for caching and queues.",
  reporting: "Producing summaries, exports, or dashboards from data.",
  requestanimationframe:
    "A browser API for running animation code before each repaint.",
  requests: "A Python library for making HTTP requests.",
  "row-locking":
    "Locking database rows so concurrent updates do not conflict.",
  s3: "Amazon's object storage service for files and static assets.",
  "satellite.js":
    "A JavaScript library for satellite orbit calculations such as SGP4.",
  "screen-capture": "Capturing the user's screen or a window as a media stream.",
  search: "Finding relevant records or content from a larger set.",
  security: "Protecting systems and data from attacks and unauthorized access.",
  "server-sent-events":
    "A browser API for receiving a stream of updates from a server.",
  "speech-recognition": "Converting spoken audio into text.",
  suncalc: "A JavaScript library for sun position and daylight calculations.",
  svg: "A vector image format that scales cleanly and can be styled with CSS.",
  "sync-engine": "The logic that keeps local and remote data consistent.",
  "tailwind-css":
    "A utility-first CSS framework for styling interfaces with small classes.",
  testcontainers:
    "A testing library that runs real services such as databases in containers.",
  testing: "Checking that code behaves correctly through automated or manual tests.",
  "transformers-js":
    "Hugging Face's JavaScript library for running transformer models in the browser.",
  "usgs-feed": "Live data feeds published by the U.S. Geological Survey.",
  validation: "Checking that input or data meets required rules before use.",
  video: "Moving image data or playback handled by the project.",
  "video-models":
    "Machine-learning models that understand or generate video.",
  visualization: "Turning data into charts, maps, or other visual forms.",
  weather: "Atmospheric conditions such as temperature, rain, and wind.",
  "weather-api":
    "A service that provides current or forecast weather data.",
  "web-app-manifest":
    "A JSON file that describes a web app's name, icons, and install behavior.",
  "web-crypto":
    "A browser API for cryptographic operations such as hashing and encryption.",
  webcodecs:
    "A browser API for low-level encoding and decoding of audio and video.",
  "whatsapp-business-api":
    "WhatsApp's API for sending and receiving business messages.",
  whisper: "OpenAI's speech-to-text model for transcribing audio.",
  workers:
    "Background execution contexts that keep heavy work off the main thread.",
};

function normalize(value: string): string {
  return value.toLowerCase().replace(/[^a-z0-9]/g, "");
}

function singularize(value: string): string {
  return value.length > 3 && value.endsWith("s") ? value.slice(0, -1) : value;
}

const DESCRIPTIONS = new Map(
  Object.entries(RAW_DESCRIPTIONS).map(([tag, definition]) => [
    normalize(tag),
    definition,
  ]),
);

const GLOSSARY_BY_KEY = new Map<string, GlossaryEntry>();
for (const entry of GLOSSARY) {
  for (const form of [entry.term, ...(entry.aliases ?? [])]) {
    const key = normalize(form);
    GLOSSARY_BY_KEY.set(key, entry);
    GLOSSARY_BY_KEY.set(singularize(key), entry);
  }
}

function lookupDescription(key: string): string | undefined {
  return DESCRIPTIONS.get(key) ?? DESCRIPTIONS.get(singularize(key));
}

function lookupGlossary(key: string): GlossaryEntry | undefined {
  return (
    GLOSSARY_BY_KEY.get(key) ?? GLOSSARY_BY_KEY.get(singularize(key))
  );
}

export function techStackEntry(
  tag: string,
  category: GlossaryCategory = "Web & code",
): GlossaryEntry {
  const key = normalize(tag);
  const description = lookupDescription(key);
  if (description) {
    return {
      id: `tech-${key}`,
      term: tag,
      definition: description,
      category,
    };
  }

  const glossary = lookupGlossary(key);
  if (glossary) return glossary;

  return {
    id: `tech-${key}`,
    term: tag,
    definition: `${tag} is one of the tools or techniques suggested for this project.`,
    category,
  };
}
