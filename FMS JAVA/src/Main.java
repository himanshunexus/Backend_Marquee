import com.sun.net.httpserver.Headers;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;

import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Map;

public class Main {
    private static final int PORT = Integer.parseInt(System.getenv().getOrDefault("PORT", "8080"));
    private static final Path STORAGE = Paths.get(System.getenv().getOrDefault("STORAGE_DIR", "storage")).toAbsolutePath().normalize();

    public static void main(String[] args) throws Exception {
        Files.createDirectories(STORAGE);

        HttpServer server = HttpServer.create(new InetSocketAddress("0.0.0.0", PORT), 0);
        server.createContext("/", Main::handleRequest);
        server.setExecutor(null);
        server.start();

        System.out.println("FMS JAVA running on http://localhost:" + PORT);
        System.out.println("Storage folder: " + STORAGE);
    }

    private static void handleRequest(HttpExchange exchange) throws IOException {
        String method = exchange.getRequestMethod();
        String path = exchange.getRequestURI().getPath();

        try {
            if (method.equals("GET") && path.equals("/")) {
                showHome(exchange);
            } else if (method.equals("GET") && path.equals("/health")) {
                sendText(exchange, 200, "Healthy");
            } else if (method.equals("GET") && path.equals("/style.css")) {
                send(exchange, 200, "text/css", css());
            } else if (method.equals("POST") && path.equals("/upload")) {
                uploadFile(exchange);
            } else if (method.equals("POST") && path.equals("/create-folder")) {
                createFolder(exchange);
            } else if (method.equals("POST") && path.equals("/create-text")) {
                createTextFile(exchange);
            } else if (method.equals("GET") && path.equals("/download")) {
                downloadFile(exchange);
            } else if (method.equals("POST") && path.equals("/delete")) {
                deleteItem(exchange);
            } else {
                sendHtml(exchange, 404, page("Not Found", "<h1>Page not found</h1><p><a href='/'>Go home</a></p>"));
            }
        } catch (Exception error) {
            error.printStackTrace();
            sendHtml(exchange, 500, page("Error", "<h1>Something went wrong</h1><p>" + escape(error.getMessage()) + "</p><p><a href='/'>Go home</a></p>"));
        }
    }

    private static void showHome(HttpExchange exchange) throws IOException {
        Map<String, String> query = parseQuery(exchange.getRequestURI().getRawQuery());
        String folder = query.getOrDefault("folder", "");
        Path currentFolder = safePath(folder);

        if (!Files.exists(currentFolder)) {
            Files.createDirectories(currentFolder);
        }

        if (!Files.isDirectory(currentFolder)) {
            sendHtml(exchange, 400, page("Bad Folder", "<h1>This is not a folder</h1><p><a href='/'>Go home</a></p>"));
            return;
        }

        StringBuilder html = new StringBuilder();
        html.append("<div class='top'><div><h1>FMS JAVA</h1><p>Upload files, create folders and create text files.</p></div></div>");
        html.append(message(query.get("message")));
        html.append(breadcrumb(folder));

        html.append("<section class='forms'>");
        html.append("<form action='/upload' method='POST' enctype='multipart/form-data'>");
        html.append("<h2>Upload File</h2>");
        html.append(hiddenFolder(folder));
        html.append("<input type='file' name='file' accept='image/*,.pdf,.txt,.doc,.docx,.zip' required>");
        html.append("<button type='submit'>Upload</button>");
        html.append("</form>");

        html.append("<form action='/create-folder' method='POST'>");
        html.append("<h2>Create Folder</h2>");
        html.append(hiddenFolder(folder));
        html.append("<input type='text' name='folderName' placeholder='Folder name' required>");
        html.append("<button type='submit'>Create Folder</button>");
        html.append("</form>");

        html.append("<form action='/create-text' method='POST' class='wide-form'>");
        html.append("<h2>Create Text File</h2>");
        html.append(hiddenFolder(folder));
        html.append("<input type='text' name='fileName' placeholder='notes.txt' required>");
        html.append("<textarea name='content' placeholder='Write your text here'></textarea>");
        html.append("<button type='submit'>Save Text File</button>");
        html.append("</form>");
        html.append("</section>");

        html.append("<section class='list'><h2>Files and Folders</h2>");

        List<Path> children = new ArrayList<>();
        try (var stream = Files.list(currentFolder)) {
            stream.sorted().forEach(children::add);
        }

        if (children.isEmpty()) {
            html.append("<div class='empty'>This folder is empty.</div>");
        } else {
            html.append("<table><thead><tr><th>Name</th><th>Type</th><th>Size</th><th>Action</th></tr></thead><tbody>");
            for (Path child : children) {
                String relative = STORAGE.relativize(child).toString().replace("\\", "/");
                String name = child.getFileName().toString();
                boolean isFolder = Files.isDirectory(child);

                html.append("<tr>");
                html.append("<td>").append(isFolder ? "Folder: " : "File: ").append(escape(name)).append("</td>");
                html.append("<td>").append(isFolder ? "Folder" : escape(contentType(name))).append("</td>");
                html.append("<td>").append(isFolder ? "-" : readableSize(Files.size(child))).append("</td>");
                html.append("<td class='actions'>");

                if (isFolder) {
                    html.append("<a class='button-link' href='/?folder=").append(url(relative)).append("'>Open</a>");
                } else {
                    html.append("<a class='button-link' href='/download?p=").append(url(relative)).append("'>Download</a>");
                }

                html.append("<form action='/delete' method='POST' onsubmit='return confirm(\"Delete this item?\")'>");
                html.append("<input type='hidden' name='p' value='").append(escape(relative)).append("'>");
                html.append("<input type='hidden' name='folder' value='").append(escape(folder)).append("'>");
                html.append("<button class='danger' type='submit'>Delete</button>");
                html.append("</form>");
                html.append("</td>");
                html.append("</tr>");
            }
            html.append("</tbody></table>");
        }

        html.append("</section>");
        sendHtml(exchange, 200, page("FMS JAVA", html.toString()));
    }

    private static void uploadFile(HttpExchange exchange) throws IOException {
        String contentType = exchange.getRequestHeaders().getFirst("Content-Type");

        if (contentType == null || !contentType.contains("multipart/form-data")) {
            redirect(exchange, "/?message=Invalid upload request");
            return;
        }

        MultipartData data = parseMultipart(exchange, contentType);
        String folder = data.fields.getOrDefault("folder", "");
        Path saveFolder = safePath(folder);
        Files.createDirectories(saveFolder);

        if (data.fileBytes == null || data.fileBytes.length == 0 || data.fileName.isBlank()) {
            redirect(exchange, "/?folder=" + url(folder) + "&message=Please select a file");
            return;
        }

        String cleanName = cleanName(data.fileName);
        Path saveTo = uniquePath(saveFolder, cleanName);
        Files.write(saveTo, data.fileBytes);

        redirect(exchange, "/?folder=" + url(folder) + "&message=File uploaded");
    }

    private static void createFolder(HttpExchange exchange) throws IOException {
        Map<String, String> form = parseForm(exchange);
        String folder = form.getOrDefault("folder", "");
        String folderName = cleanName(form.getOrDefault("folderName", ""));

        if (folderName.isBlank()) {
            redirect(exchange, "/?folder=" + url(folder) + "&message=Folder name is required");
            return;
        }

        Files.createDirectories(safePath(folder).resolve(folderName));
        redirect(exchange, "/?folder=" + url(folder) + "&message=Folder created");
    }

    private static void createTextFile(HttpExchange exchange) throws IOException {
        Map<String, String> form = parseForm(exchange);
        String folder = form.getOrDefault("folder", "");
        String fileName = cleanName(form.getOrDefault("fileName", ""));
        String content = form.getOrDefault("content", "");

        if (fileName.isBlank()) {
            redirect(exchange, "/?folder=" + url(folder) + "&message=File name is required");
            return;
        }

        if (!fileName.toLowerCase().endsWith(".txt")) {
            fileName = fileName + ".txt";
        }

        Path saveFolder = safePath(folder);
        Files.createDirectories(saveFolder);
        Path saveTo = uniquePath(saveFolder, fileName);
        Files.writeString(saveTo, content, StandardCharsets.UTF_8);

        redirect(exchange, "/?folder=" + url(folder) + "&message=Text file created");
    }

    private static void downloadFile(HttpExchange exchange) throws IOException {
        Map<String, String> query = parseQuery(exchange.getRequestURI().getRawQuery());
        Path file = safePath(query.getOrDefault("p", ""));

        if (!Files.exists(file) || Files.isDirectory(file)) {
            sendText(exchange, 404, "File not found");
            return;
        }

        Headers headers = exchange.getResponseHeaders();
        headers.set("Content-Type", contentType(file.getFileName().toString()));
        headers.set("Content-Disposition", "attachment; filename=\"" + file.getFileName() + "\"");
        exchange.sendResponseHeaders(200, Files.size(file));

        try (OutputStream output = exchange.getResponseBody()) {
            Files.copy(file, output);
        }
    }

    private static void deleteItem(HttpExchange exchange) throws IOException {
        Map<String, String> form = parseForm(exchange);
        String folder = form.getOrDefault("folder", "");
        Path item = safePath(form.getOrDefault("p", ""));

        if (Files.exists(item)) {
            if (Files.isDirectory(item)) {
                deleteFolder(item);
            } else {
                Files.delete(item);
            }
        }

        redirect(exchange, "/?folder=" + url(folder) + "&message=Deleted");
    }

    private static void deleteFolder(Path folder) throws IOException {
        try (var stream = Files.walk(folder)) {
            List<Path> items = stream.sorted((a, b) -> b.compareTo(a)).toList();
            for (Path item : items) {
                Files.deleteIfExists(item);
            }
        }
    }

    private static Path safePath(String userPath) throws IOException {
        String cleanPath = userPath == null ? "" : userPath;
        Path result = STORAGE.resolve(cleanPath).normalize();

        if (!result.startsWith(STORAGE)) {
            throw new IOException("Unsafe path");
        }

        return result;
    }

    private static Path uniquePath(Path folder, String fileName) {
        Path file = folder.resolve(fileName);

        if (!Files.exists(file)) {
            return file;
        }

        String name = fileName;
        String extension = "";
        int dot = fileName.lastIndexOf(".");

        if (dot > 0) {
            name = fileName.substring(0, dot);
            extension = fileName.substring(dot);
        }

        int count = 1;
        while (true) {
            Path next = folder.resolve(name + "-" + count + extension);
            if (!Files.exists(next)) {
                return next;
            }
            count++;
        }
    }

    private static String cleanName(String name) {
        if (name == null) {
            return "";
        }

        return name.replaceAll("[^a-zA-Z0-9._ -]", "_").trim();
    }

    private static Map<String, String> parseForm(HttpExchange exchange) throws IOException {
        String body = new String(exchange.getRequestBody().readAllBytes(), StandardCharsets.UTF_8);
        return parseQuery(body);
    }

    private static Map<String, String> parseQuery(String query) {
        Map<String, String> values = new HashMap<>();

        if (query == null || query.isBlank()) {
            return values;
        }

        String[] pairs = query.split("&");
        for (String pair : pairs) {
            String[] parts = pair.split("=", 2);
            String key = decode(parts[0]);
            String value = parts.length > 1 ? decode(parts[1]) : "";
            values.put(key, value);
        }

        return values;
    }

    private static MultipartData parseMultipart(HttpExchange exchange, String contentType) throws IOException {
        String boundary = "";
        String[] sections = contentType.split(";");

        for (String section : sections) {
            section = section.trim();
            if (section.startsWith("boundary=")) {
                boundary = "--" + section.substring("boundary=".length()).replace("\"", "");
            }
        }

        byte[] body = exchange.getRequestBody().readAllBytes();
        byte[] boundaryBytes = boundary.getBytes(StandardCharsets.ISO_8859_1);
        byte[] headerEndBytes = "\r\n\r\n".getBytes(StandardCharsets.ISO_8859_1);
        MultipartData data = new MultipartData();
        int position = 0;

        while (position < body.length) {
            int start = indexOf(body, boundaryBytes, position);
            if (start < 0) {
                break;
            }

            start += boundaryBytes.length;
            if (start + 1 < body.length && body[start] == '-' && body[start + 1] == '-') {
                break;
            }

            if (start + 1 < body.length && body[start] == '\r' && body[start + 1] == '\n') {
                start += 2;
            }

            int headerEnd = indexOf(body, headerEndBytes, start);
            if (headerEnd < 0) {
                break;
            }

            String headers = new String(body, start, headerEnd - start, StandardCharsets.ISO_8859_1);
            int contentStart = headerEnd + 4;
            int next = indexOf(body, boundaryBytes, contentStart);

            if (next < 0) {
                break;
            }

            int contentEnd = next;
            if (contentEnd >= 2 && body[contentEnd - 2] == '\r' && body[contentEnd - 1] == '\n') {
                contentEnd -= 2;
            }

            byte[] content = new byte[contentEnd - contentStart];
            System.arraycopy(body, contentStart, content, 0, content.length);

            String fieldName = headerValue(headers, "name");
            String fileName = headerValue(headers, "filename");

            if (!fileName.isBlank()) {
                data.fileName = fileName;
                data.fileBytes = content;
            } else if (!fieldName.isBlank()) {
                data.fields.put(fieldName, new String(content, StandardCharsets.UTF_8));
            }

            position = next;
        }

        return data;
    }

    private static String headerValue(String headers, String key) {
        String search = key + "=\"";
        int start = headers.indexOf(search);

        if (start < 0) {
            return "";
        }

        start += search.length();
        int end = headers.indexOf("\"", start);

        if (end < 0) {
            return "";
        }

        return headers.substring(start, end);
    }

    private static int indexOf(byte[] data, byte[] search, int start) {
        outer:
        for (int i = start; i <= data.length - search.length; i++) {
            for (int j = 0; j < search.length; j++) {
                if (data[i + j] != search[j]) {
                    continue outer;
                }
            }
            return i;
        }

        return -1;
    }

    private static String breadcrumb(String folder) {
        StringBuilder html = new StringBuilder();
        html.append("<nav class='crumbs'><a href='/'>Home</a>");

        if (folder == null || folder.isBlank()) {
            html.append("</nav>");
            return html.toString();
        }

        String[] parts = folder.split("/");
        String current = "";

        for (String part : parts) {
            if (part.isBlank()) {
                continue;
            }

            current = current.isBlank() ? part : current + "/" + part;
            html.append("<span>/</span><a href='/?folder=").append(url(current)).append("'>").append(escape(part)).append("</a>");
        }

        html.append("</nav>");
        return html.toString();
    }

    private static String hiddenFolder(String folder) {
        return "<input type='hidden' name='folder' value='" + escape(folder == null ? "" : folder) + "'>";
    }

    private static String message(String message) {
        if (message == null || message.isBlank()) {
            return "";
        }

        return "<p class='message'>" + escape(message) + "</p>";
    }

    private static String page(String title, String body) {
        return "<!DOCTYPE html><html lang='en'><head><meta charset='UTF-8'>"
                + "<meta name='viewport' content='width=device-width, initial-scale=1.0'>"
                + "<title>" + escape(title) + "</title><link rel='stylesheet' href='/style.css'></head>"
                + "<body><main>" + body + "</main></body></html>";
    }

    private static String css() {
        return """
                * { box-sizing: border-box; }
                body { margin: 0; font-family: Arial, Helvetica, sans-serif; background: #ffffff; color: #1f2937; }
                main { width: min(1100px, 100%); margin: 0 auto; padding: 28px 18px 50px; }
                h1 { margin: 0 0 8px; font-size: 32px; }
                h2 { margin: 0 0 14px; font-size: 18px; }
                p { margin-top: 0; color: #6b7280; }
                a { color: #2563eb; text-decoration: none; }
                .top { border-bottom: 1px solid #e5e7eb; padding-bottom: 20px; margin-bottom: 18px; }
                .crumbs { display: flex; flex-wrap: wrap; gap: 8px; align-items: center; margin-bottom: 20px; color: #6b7280; }
                .forms { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; margin-bottom: 28px; }
                form { border: 1px solid #e5e7eb; border-radius: 8px; padding: 16px; background: #ffffff; }
                .wide-form { grid-column: 1 / -1; }
                input, textarea { width: 100%; border: 1px solid #d1d5db; border-radius: 6px; padding: 10px; min-height: 42px; margin-bottom: 10px; font: inherit; }
                textarea { min-height: 130px; resize: vertical; }
                button, .button-link { border: 0; border-radius: 6px; min-height: 38px; padding: 9px 13px; background: #2563eb; color: white; cursor: pointer; display: inline-flex; align-items: center; justify-content: center; font-size: 14px; }
                button:hover, .button-link:hover { background: #1d4ed8; }
                .danger { background: #dc2626; }
                .danger:hover { background: #b91c1c; }
                .message { background: #f0fdf4; color: #166534; border: 1px solid #bbf7d0; border-radius: 6px; padding: 10px 12px; }
                .list { border-top: 1px solid #e5e7eb; padding-top: 22px; }
                .empty { border: 1px solid #e5e7eb; border-radius: 8px; padding: 24px; color: #6b7280; text-align: center; }
                table { width: 100%; border-collapse: collapse; border: 1px solid #e5e7eb; border-radius: 8px; overflow: hidden; }
                th, td { padding: 13px; border-bottom: 1px solid #e5e7eb; text-align: left; font-size: 14px; }
                th { background: #f9fafb; color: #374151; }
                tr:last-child td { border-bottom: 0; }
                td form { border: 0; padding: 0; display: inline; }
                .actions { display: flex; gap: 8px; flex-wrap: wrap; align-items: center; }
                @media (max-width: 760px) {
                    .forms { grid-template-columns: 1fr; }
                    table { min-width: 760px; }
                    .list { overflow-x: auto; }
                }
                """;
    }

    private static String readableSize(long size) {
        double kb = size / 1024.0;
        double mb = kb / 1024.0;

        if (mb >= 1) {
            return String.format("%.2f MB", mb);
        }

        return String.format("%.1f KB", kb);
    }

    private static String contentType(String name) {
        String lower = name.toLowerCase();

        if (lower.endsWith(".png")) {
            return "image/png";
        } else if (lower.endsWith(".jpg") || lower.endsWith(".jpeg")) {
            return "image/jpeg";
        } else if (lower.endsWith(".gif")) {
            return "image/gif";
        } else if (lower.endsWith(".pdf")) {
            return "application/pdf";
        } else if (lower.endsWith(".txt")) {
            return "text/plain";
        } else {
            return "application/octet-stream";
        }
    }

    private static String decode(String value) {
        return URLDecoder.decode(value, StandardCharsets.UTF_8);
    }

    private static String url(String value) {
        return java.net.URLEncoder.encode(value == null ? "" : value, StandardCharsets.UTF_8);
    }

    private static String escape(String value) {
        if (value == null) {
            return "";
        }

        return value
                .replace("&", "&amp;")
                .replace("<", "&lt;")
                .replace(">", "&gt;")
                .replace("\"", "&quot;")
                .replace("'", "&#39;");
    }

    private static void redirect(HttpExchange exchange, String location) throws IOException {
        exchange.getResponseHeaders().set("Location", location);
        exchange.sendResponseHeaders(302, -1);
        exchange.close();
    }

    private static void sendHtml(HttpExchange exchange, int status, String text) throws IOException {
        send(exchange, status, "text/html; charset=utf-8", text);
    }

    private static void sendText(HttpExchange exchange, int status, String text) throws IOException {
        send(exchange, status, "text/plain; charset=utf-8", text);
    }

    private static void send(HttpExchange exchange, int status, String contentType, String text) throws IOException {
        byte[] bytes = text.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().set("Content-Type", contentType);
        exchange.sendResponseHeaders(status, bytes.length);

        try (OutputStream output = exchange.getResponseBody()) {
            output.write(bytes);
        }
    }

    private static class MultipartData {
        Map<String, String> fields = new HashMap<>();
        String fileName = "";
        byte[] fileBytes;
    }
}
