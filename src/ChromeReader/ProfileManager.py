""" 
Profiler joins History, Bookmarks and LoginData modules to get all the data of a user profile
 """

from . import Folders
from . import LocalState
from .Helpers import load_json

from . import History
from . import Bookmarks
from . import LoginData
from . import WebData

import os
from warnings import warn
from functools import cached_property
import PIL
from typing_extensions import Literal, Union

class Profile(Folders.ProfileFolder, LocalState.ProfileInfo):
    '''
    This class joins the LocalState ProfileInfo (for info) with its ProfileFolder (for data)
    It also offers the user's history, bookmarks and logins.

    Use the save method to copy all the necessary files and data into a folder
    Use Profile.load method to load a previously copied folder
    '''
    """ history: History.HistorySession | None
    bookmarks: Bookmarks.BookmarksSession | None
    login_data: LoginData.LoginDataSession | None """

    def __init__(self, path, profile_dict: dict, profile_name: str | None):
        super().__init__(path)
        LocalState.ProfileInfo.__init__(self, profile_dict, profile_name)

    @cached_property
    def history(self) -> History.HistorySession | None:
        try:
            return History.create_history_session(os.path.join(self.path, "History"))
        except:
            warn(f"Failed to get history of Profile {self.name} ({self.profile_name})")
            return None
        
    @cached_property
    def bookmarks(self) -> Bookmarks.BookmarksSession | None:
        try:
            return Bookmarks.create_bookmarks_session(os.path.join(self.path, "Bookmarks"))
        except:
            warn(f"Failed to get bookmarks of Profile {self.name} ({self.profile_name})")
            return None
        
    @cached_property
    def login_data(self) -> LoginData.LoginDataSession | None:
        try:
            return LoginData.create_login_data_session(os.path.join(self.path, "Login Data"))
        except:
            warn(f"Failed to get login data of Profile {self.name} ({self.profile_name})")
            return None

    @cached_property
    def web_data(self) -> WebData.WebDataSession | None:
        try:
            return WebData.create_web_data_session(os.path.join(self.path, "Web Data"))
        except:
            warn(f"Failed to get bookmarks of Profile {self.name} ({self.profile_name})")
            return None
        
    @cached_property
    def profile_picture(self):# -> PIL.Image.Image | None:
        try:
            return PIL.Image.open(os.path.join(self.path, "Google Profile Picture.png"))
        except:
            warn(f"Failed to get profile picture of Profile {self.name} ({self.profile_name})")
            return None

    def search_all(self, query: str, mode: Literal["any", "all", "exact"] = "any", case_sensitive: bool = False) -> list[Union[History.Url, History.Visit, History.Download, WebData.MaskedCreditCard, WebData.AddressTypeToken, WebData.Autofill, Bookmarks.Url, LoginData.Login]]:
        results = []

        for s in (self.history.search_all, self.web_data.search_all, self.login_data.search_logins, self.bookmarks.search_bookmarks):
            results += s(query, mode, case_sensitive)

        return results

    def save(self, path: str, make_folder: bool = True):
        if make_folder:
            path = os.path.join(path, self.profile_name or self.name)

        os.makedirs(path, exist_ok=True)
        self.copy_all_files(path)
        self.save_as_file(path)

        return path

    @classmethod
    def load(cls, path: str) -> "Profile":
        return cls(path, profile_dict=load_json(os.path.join(path, "ProfileLocalState.json")), profile_name=os.path.split(path)[1])
        
class User:
    def __init__(self, profiles: list[Profile], user_name: str, local_state: LocalState.LocalStateSession | None = None):
        self.profiles = profiles
        self.user_name = user_name
        self.local_state = local_state

    def save(self, path: str, make_folder: bool = True):
        if make_folder:
            path = os.path.join(path, self.user_name)

        for profile in self.profiles:
            profile.save(path, make_folder=True)

    @classmethod
    def get(cls, user_path: str = f"C:/Users/{os.environ.get("USERNAME")}"): #user_data_path: str = os.path.join(os.environ['LOCALAPPDATA'], 'Google', 'Chrome', 'User Data')):
        user_data_path = os.path.join(user_path, "AppData", "Local", "Google", "Chrome", "User Data")
        user_name = os.path.split(user_path)[1]

        if os.path.exists(user_data_path):
            try:
                local_state = LocalState.create_local_state_session(os.path.join(user_data_path, "Local State"))
                profiles = [Profile(os.path.join(user_data_path, profile_name), local_state.get_profile_dict(profile_name), profile_name) for profile_name in local_state.get_profiles_names()]
                return cls(profiles, user_name, local_state)
            except:
                warn(f"User of {user_name} failed:\n{e}")
        else:
            warn(f"User Data path of {user_name} doesn't exist.")

    @classmethod
    def load(cls, path: str):
        profiles_names = os.listdir(path)
        profiles = [Profile.load(os.path.join(path, profile_name)) for profile_name in profiles_names]
        return cls(profiles, os.path.split(path)[1])

class UserManager:
    def __init__(self, users: list[User]):
        self.users = users

    def save(self, path: str):#, make_folder: bool = True):
        """ if make_folder:
            path = os.path.join(path, self.profile_name or self.name) """

        for user in self.users:
            user.save(path, make_folder=True)

    @classmethod
    def get(cls, users_path: str = r"C://Users"):
        users_names = [u for u in os.listdir(users_path) if os.path.isdir(os.path.join(users_path, u)) and u not in ("Default", "Default User", "All Users", "Public")]
        users = [User.get(os.path.join(users_path, user_name)) for user_name in users_names]
        users = [u for u in users if u is not None]
        return cls(users)

    @classmethod
    def load(cls, path: str):
        users_names = os.listdir(path)
        users = [User.load(os.path.join(path, user_name)) for user_name in users_names]
        return cls(users)
    
    
if __name__ == "__main__":
    user_manager = UserManager.get()
    user_manager.save("Test")