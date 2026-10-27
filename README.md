# Network Security Laboratories - University of Cagliari

## Lab 1. Network Architectures

### TCP: line-based server [[lab-01/task1.py]]

Here I used the low-level approach using raw socket 
connection and threading in Python

Official Python documentation 
- [threading — Thread-based parallelism](https://docs.python.org/3/library/threading.html)
- [socket — Low-level networking interface](https://docs.python.org/3/library/socket.html#socket.socket.makefile)

### HTTP: mini API [[lab-01/task2.py]]

At First I've created an HTTP server using `http.server` library, 
but then I didn't like this implementation, because I wanted more control of every request and response. 
So I reimplemented it using sockets.

Simple way:
- [Create HTTP server in Python](https://flaviocopes.com/python-http-server/)
- [http.server](https://docs.python.org/3/library/http.server.html#)

Or using `sockets` for the low-level implementation like I did.

### HTTPS: TLS, session and mTLS [[lab-01/task3.py]]

Same implementation as in the 2nd task, just wrapping everything
inside the Secure Socket Layer (SSL)

- [MDN HTTP Messages](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Messages) 
- [SSL Python Library](https://docs.python.org/3/library/ssl.html#server-side-operation)
- [MDN Using HTTP Cookies](https://developer.mozilla.org/en-US/docs/Web/HTTP/Guides/Cookies)
- [TLS vs mTLS](https://www.azion.com/en/learning/tls/mtls-vs-tls/)

Creation of self-signed certificate using openssl:
```bash
openssl req -x509 -nodes -days 180 -newkey rsa:2048 \
-keyout key.pem \
-out cert.pem \
-subj "/CN=netsec.lab" \
-addext "subjectAltName = DNS:server.netsec.lab"
```

### HTTP/3: QUIC [[lab-01/task4.py]]

HTTP/3 (based on UDP) came to replace the slow and reliable TCP protocol used since HTTP/1

**QUIC** is the heart of HTTP/3. 
In order to understand HTTP/3 you should first understand how the QUIC works.

In TCP we send a pile of bytes. 
QUIC sends **packets** and inside packets are **frames**:
- Stream Frame: Actual Webpage data
- ACK Frame: Tells the other side 'I got your packet'
- CRYPTO Frame: Handles the security handshake.
- PADDING Frame: Makes packets a certain size to prevent hackers to guess what is inside.

**QPACK** compresses headers.

Build QUIC from scratch is too complex. It handles too much stuff 
(encryption, congestion control, stream management).

So for this task I'm going to use the `aioquic` Python Library

QUIC uses IDs to keep track of a conversation:
- Even numbers - things that client starts
- Odd numbers - things that server starts

Useful links: 
- [Aioquic Documentation](https://aioquic.readthedocs.io/en/latest/)
- [Build Your Own HTTP/3 Server](https://ranti.dev/blog/http3-quic-server)
- [Getting Started with HTTP/3 in Python](https://abibeh.medium.com/getting-started-with-http-3-in-python-7f89ae3fbdc5)
- [PyCryptodome Documentation](https://www.pycryptodome.org/src/introduction)

### Onion: hidden service [[lab-01/task5.py]]

- [Host your own Tor hidden service!](https://gist.github.com/maximousblk/2f7cb476a528e23a717093cd9cd22560#tldr)
- [Python create a Web HTTP Server](https://flaviocopes.com/python-http-server/)

Implemented using `http.server` python library to simplify.
