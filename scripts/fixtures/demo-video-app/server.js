/** Serves public/ on PORT (default 5173). */
import fs from "node:fs";
import http from "node:http";

const types = { ".html": "text/html", ".js": "text/javascript", ".css": "text/css" };

http
  .createServer((request, response) => {
    const name = request.url === "/" ? "/index.html" : request.url.split("?")[0];
    const file = new URL(`./public${name}`, import.meta.url);
    if (!fs.existsSync(file)) return response.writeHead(404).end();
    response.writeHead(200, { "content-type": types[name.slice(name.lastIndexOf("."))] ?? "text/plain" });
    response.end(fs.readFileSync(file));
  })
  .listen(Number(process.env.PORT ?? 5173));
