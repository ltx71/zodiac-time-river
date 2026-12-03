/*
 * 《十二生肖·灵兽星河》可选本地静态服务器
 * 作者：罗天祥 | 版权：© 2026 罗天祥，保留所有权利
 *
 * 兼容 Java 8+，只使用 JDK 自带的 com.sun.net.httpserver。
 * 用法：在项目根目录执行
 *   javac -encoding UTF-8 -d server server/ZodiacServer.java
 *   java -cp server ZodiacServer
 * 然后访问 http://127.0.0.1:8080/
 *
 * 说明：网页本身可直接双击 index.html 离线打开；本服务器仅用于
 * 需要 http:// 环境时（例如部分浏览器对 file:// 的本地存储限制）。
 */
import com.sun.net.httpserver.Headers;
import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpHandler;
import com.sun.net.httpserver.HttpServer;

import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.concurrent.Executors;

public final class ZodiacServer {

    private static final int DEFAULT_PORT = 8080;

    private ZodiacServer() {
    }

    public static void main(String[] args) throws Exception {
        int port = DEFAULT_PORT;
        if (args.length > 0) {
            try {
                port = Integer.parseInt(args[0]);
            } catch (NumberFormatException ignored) {
                System.out.println("端口参数无效，使用默认端口 " + DEFAULT_PORT);
            }
        }

        final Path root = Paths.get(System.getProperty("user.dir")).toAbsolutePath().normalize();
        if (!Files.isRegularFile(root.resolve("index.html"))) {
            System.err.println("未在项目根目录找到 index.html。");
            System.err.println("请在《罗天祥 张绍康的小组作业》文件夹根目录运行本服务器。");
            System.exit(1);
        }

        HttpServer server = HttpServer.create(new InetSocketAddress("127.0.0.1", port), 0);
        server.createContext("/", new StaticHandler(root));
        server.setExecutor(Executors.newFixedThreadPool(4));
        server.start();

        System.out.println("《十二生肖·灵兽星河》本地服务器已启动");
        System.out.println("地址：http://127.0.0.1:" + port + "/");
        System.out.println("按 Ctrl+C 停止。网页本身也可直接双击 index.html 离线浏览。");
    }

    private static final class StaticHandler implements HttpHandler {
        private final Path root;

        private StaticHandler(Path root) {
            this.root = root;
        }

        @Override
        public void handle(HttpExchange exchange) throws IOException {
            try {
                String method = exchange.getRequestMethod();
                if (!"GET".equalsIgnoreCase(method) && !"HEAD".equalsIgnoreCase(method)) {
                    sendText(exchange, 405, "Method Not Allowed");
                    return;
                }

                String requestPath = exchange.getRequestURI().getPath();
                if (requestPath == null || requestPath.length() == 0 || "/".equals(requestPath)) {
                    requestPath = "/index.html";
                }

                Path file = root.resolve(requestPath.substring(1)).normalize();
                if (!file.startsWith(root) || !Files.isRegularFile(file)) {
                    sendText(exchange, 404, "这一页藏在星图之外。");
                    return;
                }

                byte[] body = Files.readAllBytes(file);
                Headers headers = exchange.getResponseHeaders();
                headers.set("Content-Type", mimeType(file));
                headers.set("X-Content-Type-Options", "nosniff");
                headers.set("Cache-Control", "no-cache");
                headers.set("Access-Control-Allow-Origin", "*");

                if ("HEAD".equalsIgnoreCase(method)) {
                    exchange.sendResponseHeaders(200, -1);
                } else {
                    exchange.sendResponseHeaders(200, body.length);
                    OutputStream out = exchange.getResponseBody();
                    try {
                        out.write(body);
                    } finally {
                        out.close();
                    }
                }
            } catch (Exception error) {
                try {
                    sendText(exchange, 500, "服务器读取文件时出错。");
                } catch (Exception ignored) {
                    // 连接可能已关闭
                }
            } finally {
                exchange.close();
            }
        }

        private static void sendText(HttpExchange exchange, int status, String text) throws IOException {
            byte[] body = text.getBytes(StandardCharsets.UTF_8);
            exchange.getResponseHeaders().set("Content-Type", "text/plain; charset=utf-8");
            exchange.sendResponseHeaders(status, body.length);
            OutputStream out = exchange.getResponseBody();
            try {
                out.write(body);
            } finally {
                out.close();
            }
        }

        private static String mimeType(Path file) {
            String name = file.getFileName().toString().toLowerCase();
            if (name.endsWith(".html") || name.endsWith(".htm")) {
                return "text/html; charset=utf-8";
            }
            if (name.endsWith(".css")) {
                return "text/css; charset=utf-8";
            }
            if (name.endsWith(".js")) {
                return "application/javascript; charset=utf-8";
            }
            if (name.endsWith(".json")) {
                return "application/json; charset=utf-8";
            }
            if (name.endsWith(".svg")) {
                return "image/svg+xml";
            }
            if (name.endsWith(".png")) {
                return "image/png";
            }
            if (name.endsWith(".jpg") || name.endsWith(".jpeg")) {
                return "image/jpeg";
            }
            if (name.endsWith(".webp")) {
                return "image/webp";
            }
            if (name.endsWith(".ico")) {
                return "image/x-icon";
            }
            if (name.endsWith(".woff")) {
                return "font/woff";
            }
            if (name.endsWith(".woff2")) {
                return "font/woff2";
            }
            if (name.endsWith(".pptx")) {
                return "application/vnd.openxmlformats-officedocument.presentationml.presentation";
            }
            if (name.endsWith(".pdf")) {
                return "application/pdf";
            }
            return "application/octet-stream";
        }
    }
}
