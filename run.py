#!/usr/bin/env python3

import sys
import os
import argparse
import app.cli as cli
import app.web as web

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

parser = argparse.ArgumentParser(description="Run the AI Chat App")
parser.add_argument("--port", "-p", type=int, default=8080, help="Port to run the web server on (default: 8080)")
parser.add_argument("--run", "-r", type=str, choices=["web", "cli"], default="web", help="Choose to run the web app or CLI app (default: web)")

args = parser.parse_args()

if __name__ == '__main__':
    if args.run == "cli":
        try:
            cli.run_app = True
            cli.chat()
        except KeyboardInterrupt:
            print("\n\nChat interrupted. Goodbye!")
        except Exception as e:
            print(f"Error: {e}")
            print("Exiting...")
            cli.run_app = False
            sys.exit(1)
    elif args.run == "web":
        print("Starting AI Chat Web App...")
        print(f"Open http://localhost:{args.port} in your browser")
        print("Press Ctrl+C to stop the server")
        
        try:
            web.socketio.run(web.app, debug=False, host='0.0.0.0', port=args.port)
        except KeyboardInterrupt:
            print("\nServer stopped. Goodbye!")
        except Exception as e:
            print(f"Error starting server: {e}")
            sys.exit(1)
    else:
        print("Invalid mode. Use --run web or --run cli.")
        sys.exit(1)