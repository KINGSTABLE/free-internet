import sys
import pproxy

# Run the SOCKS5 proxy with auth: user 'proxyuser', pass 'proxypass123'
# Change these if you want stronger creds – redeploy after edit
args = ['-l', 'socks5://0.0.0.0:1080', '-u', 'proxyuser', '-p', 'proxypass123', '-v']  # -v for some logs if needed

sys.argv[1:] = args  # Trick pproxy into thinking these are CLI args
pproxy.main()  # This starts the server and blocks forever (perfect for Koyeb worker)
