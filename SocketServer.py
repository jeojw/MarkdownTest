import os
import socket
from datetime import datetime

class SocketServer:
    def __init__(self):
        self.buffer_size = 1024  # 버퍼 크기 설정
        with open('./response.bin', 'rb') as file:
            self.RESPONSE = file.read()  # 응답 파일 읽기

        self.DIR_PATH = './request'
        self.createDir(self.DIR_PATH)

    def createDir(self, path):
        """디렉토리 생성"""
        try:
            if not os.path.exists(path):
                os.makedirs(path)
        except OSError:
            print("Error: Failed to create the directory.")

    def run(self, ip, port):
        """서버 실행"""
        # 소켓 생성
        self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.sock.bind((ip, port))
        self.sock.listen(10)

        print("Start the socket server...")
        print("\nCtrl+C for stopping the server!\n")

        try:
            while True:
                # 클라이언트의 요청 대기
                clnt_sock, req_addr = self.sock.accept()
                clnt_sock.settimeout(5.0)  # 타임아웃 설정 (5초)
                print("Request message... \n\n")

                response = b""

                while True:
                    try:
                        chunk = clnt_sock.recv(self.buffer_size)
                        if not chunk:
                            break
                        response += chunk
                    except socket.timeout:
                        break

                now = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
                filename = os.path.join(self.DIR_PATH, f"{now}.bin")
                with open(filename, "wb") as f:
                    f.write(response)

                try:
                    header, body = response.split(b"\r\n\r\n", 1)

                    boundary = None
                    for line in header.split(b"\r\n"):
                        if b"boundary=" in line:
                            boundary = line.split(b"boundary=")[1]
                            break

                    if boundary:
                        parts = body.split(b"--" + boundary)
                        for part in parts:
                            if b"Content-Type: image" in part:
                                img_header, img_data = part.split(b"\r\n\r\n", 1)
                                img_data = img_data.strip(b"\r\n--")

                                img_filename = os.path.join(self.DIR_PATH, f"{now}.jpg")
                                with open(img_filename, "wb") as img_file:
                                    img_file.write(img_data)
                                print(f"Image saved: {img_filename}")
                except Exception as e:
                    print("No multipart image found:", e)

                # 응답 전송
                clnt_sock.sendall(self.RESPONSE)

                # 클라이언트 소켓 닫기
                clnt_sock.close()

        except KeyboardInterrupt:
            print("\n\nStop the server...")

        # 서버 소켓 닫기
        self.sock.close()


if __name__ == "__main__":
    server = SocketServer()
    server.run("0.0.0.0", 8000)
