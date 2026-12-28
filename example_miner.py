"""One request on stdin, one response on stdout. Never starts a server."""
import sys
from transport import MAX_BYTES,respond

if __name__=='__main__':
    try:
        uid=int(sys.argv[1])
        if uid<0:
            raise ValueError("Invalid UID")
        sys.stdout.buffer.write(respond(sys.stdin.buffer.read(MAX_BYTES+1),uid))
    except (IndexError,ValueError):
        sys.exit("Rejected local request")
