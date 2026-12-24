# a test copy of the app with the two new files joined (the line HOOKS NEEDED.md asks for)
import os,sys; sys.path.insert(0,"engine"); assert os.environ.get("APP_NOTE"); import flow_tools, build_from_reference
try: import build_add_agent
except ImportError: pass
import app
if __name__=="__main__": app.main()
