"""Reusable window-specific bitmap, with explicit PrintWindow flags."""
import ctypes
from PIL import Image
import win32gui,win32ui
class WindowBitmap:
 def __init__(self,hwnd,flags=2):
  self.hwnd=hwnd;self.flags=flags
  l,t,r,b=win32gui.GetWindowRect(hwnd);self.size=(r-l,b-t)
  self.hdc=win32gui.GetWindowDC(hwnd);self.src=None;self.mem=None;self.bmp=None;self.old=None
  if not self.hdc:raise OSError("window DC unavailable")
  try:
   self.src=win32ui.CreateDCFromHandle(self.hdc);self.mem=self.src.CreateCompatibleDC()
   self.bmp=win32ui.CreateBitmap();self.bmp.CreateCompatibleBitmap(self.src,*self.size)
   self.old=self.mem.SelectObject(self.bmp)
   self.print_window=ctypes.windll.user32.PrintWindow
   self.print_window.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_uint];self.print_window.restype=ctypes.c_int
  except Exception:self.close();raise
 def grab(self):
  if not win32gui.IsWindow(self.hwnd):raise OSError("window closed")
  l,t,r,b=win32gui.GetWindowRect(self.hwnd)
  if (r-l,b-t)!=self.size:raise OSError(f"window size changed from {self.size} to {(r-l,b-t)}")
  self.mem.PatBlt((0,0),self.size,0x00000042)
  if not self.print_window(self.hwnd,self.mem.GetSafeHdc(),self.flags):raise OSError("PrintWindow failed")
  return Image.frombuffer("RGB",self.size,self.bmp.GetBitmapBits(True),"raw","BGRX",0,1).copy()
 def close(self):
  if self.mem is not None:
   if self.old is not None:self.mem.SelectObject(self.old);self.old=None
   self.mem.DeleteDC();self.mem=None
  if self.bmp is not None:win32gui.DeleteObject(self.bmp.GetHandle());self.bmp=None
  if self.hdc:win32gui.ReleaseDC(self.hwnd,self.hdc);self.hdc=None
  self.src=None
