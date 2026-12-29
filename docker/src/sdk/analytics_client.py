#$Id$
from io import StringIO
import urllib
import json
import requests
import math
import time
from abc import ABC, abstractmethod
from typing import Optional


class AuthBase(ABC):
    is_remote: bool

    @abstractmethod
    def get_access_token(self) -> str:
        """Return a valid access token (refreshing it if necessary)."""
        ...


class RemoteClientAuth(AuthBase):
    """For browser clients: token is provided directly and not refreshed."""
    def __init__(self, access_token: str):
        self.is_remote = True
        self._access_token = access_token

    def get_access_token(self) -> str:
        return self._access_token

    
class LocalClientAuth(AuthBase):
    """For desktop clients: uses client_id/secret + refresh_token to fetch new access tokens."""

    def __init__(self, client_id: str, client_secret: str, refresh_token: str):
        self.client_id = client_id
        self.client_secret = client_secret
        self.refresh_token = refresh_token
        self._access_token: Optional[str] = None
        self.is_remote = False

    def get_access_token(self) -> str:
        return self._access_token

    def set_access_token(self, access_token: str):
        self._access_token = access_token


class AnalyticsClient:
    """
    AnalyticsClient provides the python based language binding to the https based API of Zoho Analytics.
    """

    CLIENT_VERSION = "2.6.0"
    COMMON_ENCODE_CHAR = "UTF-8"

    def __init__(self, auth: AuthBase):
        """
        Creates a new C{AnalyticsClient} instance.
        @param client_id: User client id for OAUth
        @type client_id:string
        @param client_secret: User client secret for OAuth
        @type client_secret:string
        @param refresh_token: User's refresh token for OAUth).
        @type refresh_token:string
        """

        self.proxy = False
        self.proxy_host = None
        self.proxy_port = None
        self.proxy_user_name = None
        self.proxy_password = None

        self.accounts_server_url = "https://accounts.zoho.com"
        self.analytics_server_url = "https://analyticsapi.zoho.com"

        self.auth = auth

        # self.client_id = client_id
        # self.client_secret = client_secret
        # self.refresh_token = refresh_token
        # self.access_token = None


    @classmethod
    def from_access_token(cls, access_token: str) -> "AnalyticsClient":
        """Factory for remote clients."""
        return cls(RemoteClientAuth(access_token))
    
    @classmethod
    def from_refresh_token(
        cls, client_id: str, client_secret: str, refresh_token: str
    ) -> "AnalyticsClient":
        """Factory for desktop-style clients."""
        return cls(LocalClientAuth(client_id, client_secret, refresh_token))



    def get_org_instance(self, org_id):
        """
        Returns a new C{OrgAPI} instance.
        @param org_id: The id of the organization.
        @type org_id:string
        """
        org_instance = AnalyticsClient.OrgAPI(self, org_id)
        return org_instance

    def get_workspace_instance(self, org_id, workspace_id):
        """
        Returns a new C{WorkspaceAPI} instance.
        @param org_id: The id of the organization.
        @type org_id:string
        @param workspace_id: The id of the workspace.
        @type workspace_id:string
        """
        workspace_instance = AnalyticsClient.WorkspaceAPI(self, org_id, workspace_id)
        return workspace_instance

    def get_view_instance(self, org_id, workspace_id, view_id):
        """
        Returns a new C{ViewAPI} instance.
        @param org_id: The id of the organization.
        @type org_id:string
        @param workspace_id: The id of the workspace.
        @type workspace_id:string
        @param view_id: The id of the view.
        @type view_id:string
        """
        view_instance = AnalyticsClient.ViewAPI(self, org_id, workspace_id, view_id)
        return view_instance    

    def get_bulk_instance(self, org_id, workspace_id):
        """
        Returns a new C{BulkAPI} instance.
        @param org_id: The id of the organization.
        @type org_id:string
        @param workspace_id: The id of the workspace.
        @type workspace_id:string
        """
        data_instance = AnalyticsClient.BulkAPI(self, org_id, workspace_id)
        return data_instance


    def get_orgs(self):
        """
        Returns list of all accessible organizations.
        @return: Organization list.
        @rtype:list
        @raise ServerError: If the server has received the request but did not process the request 
        due to some error.
        @raise ParseError: If the server has responded but client was not able to parse the response.
        """
        endpoint = "/restapi/v2/orgs"
        response = self.send_api_request("GET", endpoint, None, None)
        return response["data"]["orgs"]

    def get_workspaces(self):
        """
        Returns list of all accessible workspaces.
        @return: Workspace list.
        @rtype:list
        @raise ServerError: If the server has received the request but did not process the request 
        due to some error.
        @raise ParseError: If the server has responded but client was not able to parse the response.
        """
        endpoint = "/restapi/v2/workspaces"
        response = self.send_api_request("GET", endpoint, None, None)
        return response["data"]

    def get_owned_workspaces(self):
        """
        Returns list of owned workspaces.
        @return: Workspace list.
        @rtype:list
        @raise ServerError: If the server has received the request but did not process the request 
        due to some error.
        @raise ParseError: If the server has responded but client was not able to parse the response.
        """
        endpoint = "/restapi/v2/workspaces/owned"
        response = self.send_api_request("GET", endpoint, None, None)
        return response["data"]["workspaces"]

    def get_shared_workspaces(self):
        """
        Returns list of shared workspaces.
        @return: Workspace list.
        @rtype:list
        @raise ServerError: If the server has received the request but did not process the request 
        due to some error.
        @raise ParseError: If the server has responded but client was not able to parse the response.
        """
        endpoint = "/restapi/v2/workspaces/shared"
        response = self.send_api_request("GET", endpoint, None, None)
        return response["data"]["workspaces"]

    def get_recent_views(self):
        """
        Returns list of recently accessed views.
        @return: View list.
        @rtype:list
        @raise ServerError: If the server has received the request but did not process the request 
        due to some error.
        @raise ParseError: If the server has responded but client was not able to parse the response.
        """
        endpoint = "/restapi/v2/recentviews"
        response = self.send_api_request("GET", endpoint, None, None)
        return response["data"]["views"]

    def get_dashboards(self):
        """
        Returns list of all accessible dashboards.
        @return: Dashboard list.
        @rtype:list
        @raise ServerError: If the server has received the request but did not process the request 
        due to some error.
        @raise ParseError: If the server has responded but client was not able to parse the response.
        """
        endpoint = "/restapi/v2/dashboards"
        response = self.send_api_request("GET", endpoint, None, None)
        return response["data"]

    def get_owned_dashboards(self):
        """
        Returns list of owned dashboards.
        @return: Dashboard list.
        @rtype:list
        @raise ServerError: If the server has received the request but did not process the request 
        due to some error.
        @raise ParseError: If the server has responded but client was not able to parse the response.
        """
        endpoint = "/restapi/v2/dashboards/owned"
        response = self.send_api_request("GET", endpoint, None, None)
        return response["data"]["views"]

    def get_shared_dashboards(self):
        """
        Returns list of shared dashboards.
        @return: Dashboard list.
        @rtype:list
        @raise ServerError: If the server has received the request but did not process the request 
        due to some error.
        @raise ParseError: If the server has responded but client was not able to parse the response.
        """
        endpoint = "/restapi/v2/dashboards/shared"
        response = self.send_api_request("GET", endpoint, None, None)
        return response["data"]["views"]

    def get_workspace_details(self, workspace_id):
        """
        Returns details of the specified workspace.
        @param workspace_id: Id of the workspace.
        @type workspace_id: string
        @raise ServerError: If the server has received the request but did not process the request due to some error.
        @raise ParseError: If the server has responded but client was not able to parse the response.
        @return: Workspace details.
        @rtype:dictionary
        """
        endpoint = "/restapi/v2/workspaces/" + workspace_id
        response = self.send_api_request("GET", endpoint, None, None)
        return response["data"]["workspaces"]   
            
    def get_view_details(self, view_id, config = {}):
        """
        Returns details of the specified view.
        @param view_id: Id of the view.
        @type view_id: string
        @param config: Contains any additional control parameters. Can be C{None}.
        @type config:dictionary
        @raise ServerError: If the server has received the request but did not process the request due to some error.
        @raise ParseError: If the server has responded but client was not able to parse the response.
        @return: View details.
        @rtype:dictionary
        """
        endpoint = "/restapi/v2/views/" + view_id
        response = self.send_api_request("GET", endpoint, config, None)
        return response["data"]["views"]  


    class OrgAPI:
        """
        OrgAPI contains organization level operations.
        """
        def __init__(self, ac, org_id):
            self.ac = ac
            self.request_headers = {}
            self.request_headers["ZANALYTICS-ORGID"] = org_id

        def create_workspace(self, workspace_name, config = {}):
            """
            Create a blank workspace in the specified organization.
            @param workspace_name: The name of the workspace.
            @type workspace_name:string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Created workspace id.
            @rtype:string
            """
            config["workspaceName"] = workspace_name
            endpoint = "/restapi/v2/workspaces/"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return int(response["data"]["workspaceId"])

        def get_admins(self):
            """
            Returns list of admins for a specified organization.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Organization admin list.
            @rtype:list
            """
            endpoint = "/restapi/v2/orgadmins"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["orgAdmins"]

        def get_users(self):
            """
            Returns list of users for the specified organization.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: User list.
            @rtype:list
            """
            endpoint = "/restapi/v2/users"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["users"]

        def add_users(self, email_ids, config = {}):
            """
            Add users to the specified organization.
            @param email_ids: The email address of the users to be added.
            @type email_ids:list
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            endpoint = "/restapi/v2/users"
            self.ac.send_api_request("POST", endpoint, config, self.request_headers)

        def remove_users(self, email_ids, config = {}):
            """
            Remove users from the specified organization.
            @param email_ids: The email address of the users to be removed.
            @type email_ids:list
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            endpoint = "/restapi/v2/users"
            self.ac.send_api_request("DELETE", endpoint, config, self.request_headers)

        def activate_users(self, email_ids, config = {}):
            """
            Activate users in the specified organization.
            @param email_ids: The email address of the users to be activated.
            @type email_ids:list
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            endpoint = "/restapi/v2/users/active"
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def deactivate_users(self, email_ids, config = {}):
            """
            Deactivate users in the specified organization.
            @param email_ids: The email address of the users to be deactivated.
            @type email_ids:list
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            endpoint = "/restapi/v2/users/inactive"
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def change_user_role(self, email_ids, role, config = {}):
            """
            Change role for the specified users.
            @param email_ids: The email address of the users to be deactivated.
            @type email_ids:list
            @param role: New role for the users.
            @type role:string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            config["role"] = role
            endpoint = "/restapi/v2/users/role"
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)    

        def get_subscription_details(self):
            """
            Returns subscription details of the specified organization.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Subscription details.
            @rtype:dictionary
            """
            endpoint = "/restapi/v2/subscription"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["subscription"]


        def get_resource_details(self):
            """
            Returns resource usage details of the specified organization.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Resource details.
            @rtype:dictionary
            """
            endpoint = "/restapi/v2/resources"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["resourceDetails"]    

        def get_meta_details(self, workspace_name, view_name):
            """
            Returns details of the specified workspace/view.
            @param workspace_name: Name of the workspace.
            @type workspace_name:string
            @param view_name: Name of the view.
            @type view_name:string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Workspace (or) View meta details.
            @rtype:dictionary
            """
            config = {}
            config["workspaceName"] = workspace_name
            if view_name != None:
                config["viewName"] = view_name
            endpoint = "/restapi/v2/metadetails"    
            response = self.ac.send_api_request("GET", endpoint, config, self.request_headers)
            return response["data"]


    class WorkspaceAPI:
        """
        WorkspaceAPI contains workspace level operations.
        """
        def __init__(self, ac, org_id, workspace_id):
            self.ac = ac
            self.endpoint = "/restapi/v2/workspaces/" + workspace_id
            self.request_headers = {}
            self.request_headers["ZANALYTICS-ORGID"] = org_id 

        def copy(self, new_workspace_name, config = {}, dest_org_id = None):
            """
            Copy the specified workspace from one organization to another or within the organization.
            @param new_workspace_name: Name of the new workspace.
            @type new_workspace_name: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @param dest_org_id: Id of the organization where the destination workspace is present. Can be C{None}.
            @type dest_org_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Copied workspace id.
            @rtype:string
            """
            config["newWorkspaceName"] = new_workspace_name
            headers = self.request_headers.copy()
            if bool(dest_org_id):
                headers["ZANALYTICS-DEST-ORGID"] = dest_org_id
            response = self.ac.send_api_request("POST", self.endpoint, config, headers)
            return int(response["data"]["workspaceId"])

        def rename(self, workspace_name, config = {}):
            """
            Rename a specified workspace in the organization.
            @param workspace_name: New name for the workspace.
            @type workspace_name: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["workspaceName"] = workspace_name
            response = self.ac.send_api_request("PUT", self.endpoint, config, self.request_headers)

        def delete(self):
            """
            Delete a specified workspace in the organization.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            response = self.ac.send_api_request("DELETE", self.endpoint, None, self.request_headers)

        def get_secret_key(self, config = {}):
            """
            Returns the secret key of the specified workspace.
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Workspace secret key.
            @rtype:string
            """
            endpoint = self.endpoint + "/secretkey"
            response = self.ac.send_api_request("GET", endpoint, config, self.request_headers)
            return response["data"]["workspaceKey"]

        def add_favorite(self):
            """
            Adds a specified workspace as favorite.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/favorite"
            response = self.ac.send_api_request("POST", endpoint, None, self.request_headers)

        def remove_favorite(self):
            """
            Remove a specified workspace from favorite.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/favorite"
            response = self.ac.send_api_request("DELETE", endpoint, None, self.request_headers)

        def add_default(self):
            """
            Adds a specified workspace as default.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/default"
            response = self.ac.send_api_request("POST", endpoint, None, self.request_headers)

        def remove_default(self):
            """
            Remove a specified workspace from default.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/default"
            response = self.ac.send_api_request("DELETE", endpoint, None, self.request_headers)

        def get_admins(self):
            """
            Returns list of admins for the specified workspace.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Workspace admin list.
            @rtype:list
            """
            endpoint = self.endpoint + "/admins"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["workspaceAdmins"]

        def add_admins(self, email_ids, config = {}):
            """
            Add admins for the specified workspace.
            @param email_ids: The email address of the admin users to be added.
            @type email_ids: list
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            endpoint = self.endpoint + "/admins"
            self.ac.send_api_request("POST", endpoint, config, self.request_headers)

        def remove_admins(self, email_ids, config = {}):
            """
            Remove admins from the specified workspace.
            @param email_ids: The email address of the admin users to be removed.
            @type email_ids: list
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            endpoint = self.endpoint + "/admins"
            self.ac.send_api_request("DELETE", endpoint, config, self.request_headers)

        def get_share_info(self):
            """
            Returns shared details of the specified workspace.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Workspace share info.
            @rtype:dictionary
            """
            endpoint = self.endpoint + "/share"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]   

        def share_views(self, view_ids, email_ids, permissions, config = {}):
            """
            Share views to the specified users.
            @param view_ids: View ids which to be shared.
            @type view_ids: list
            @param email_ids: The email address of the users to whom the views need to be shared.
            @type email_ids: list
            @param permissions: Contains permission details.
            @type permissions: dictionary
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["viewIds"] = view_ids
            config["emailIds"] = email_ids
            config["permissions"] = permissions
            endpoint = self.endpoint + "/share"
            self.ac.send_api_request("POST", endpoint, config, self.request_headers)

        def remove_share(self, view_ids, email_ids, config = {}):
            """
            Remove shared views for the specified users.
            @param view_ids: View ids whose sharing needs to be removed.
            @type view_ids: list
            @param email_ids: The email address of the users to whom the sharing need to be removed.
            @type email_ids: list
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            if view_ids != None:
                config["viewIds"] = view_ids
            endpoint = self.endpoint + "/share"    
            self.ac.send_api_request("DELETE", endpoint, config, self.request_headers)

        def get_shared_details_for_views(self, view_ids):
            """
            Returns shared details of the specified views.
            @param view_ids: View ids for which sharing details are required.
            @type view_ids: list
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Shared information.
            @rtype:list
            """
            config = {}
            config["viewIds"] = view_ids
            endpoint = self.endpoint + "/share/shareddetails"
            response = self.ac.send_api_request("GET", endpoint, config, self.request_headers)
            return response["data"]["sharedDetails"]

        def get_folders(self):
            """
            Returns list of all accessible folders for the specified workspace.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Folder list.
            @rtype:list
            """
            endpoint = self.endpoint + "/folders"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["folders"]
            
        def create_folder(self, folder_name, config = {}):
            """
            Create a folder in the specified workspace.
            @param folder_name: Name of the folder to be created.
            @type folder_name: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Created folder id.
            @rtype:string
            """
            config["folderName"] = folder_name
            endpoint = self.endpoint + "/folders"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return int(response["data"]["folderId"])                               
         
        def get_views(self, config = {}):
            """
            Returns list of all accessible views for the specified workspace.
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: View list.
            @rtype:list
            """
            endpoint = self.endpoint + "/views"
            response = self.ac.send_api_request("GET", endpoint, config, self.request_headers)
            return response["data"]["views"]

        def create_table(self, table_design):
            """
            Create a table in the specified workspace.
            @param table_design: Table structure.
            @type table_design: dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: created table id.
            @rtype:string
            """
            config = {}
            config["tableDesign"] = table_design
            endpoint = self.endpoint + "/tables"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return int(response["data"]["viewId"])

        def create_query_table(self, sql_query, query_table_name, config = {}):
            """
            Create a new query table in the workspace.
            @param sql_query: SQL query to construct the query table.
            @type sql_query: string
            @param query_table_name: Name of the query table to be created.
            @type query_table_name: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: created table id.
            @rtype:string
            """
            config["sqlQuery"] = sql_query
            config["queryTableName"] = query_table_name
            endpoint = self.endpoint + "/querytables"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return int(response["data"]["viewId"])

        def edit_query_table(self, view_id, sql_query, config = {}):
            """
            Update the mentioned query table in the workspace.
            @param view_id: Id of the query table to be updated.
            @type view_id: string
            @param sql_query: New SQL query to be updated.
            @type sql_query: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["sqlQuery"] = sql_query
            endpoint = self.endpoint + "/querytables/" + view_id
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def copy_views(self, view_ids, dest_workspace_id, config = {}, dest_org_id = None):
            """
            Copy the specified views from one workspace to another workspace.
            @param view_ids: The id of the views to be copied.
            @type view_ids: list
            @param dest_workspace_id: The destination workspace id.
            @type dest_workspace_id: string
            @param dest_org_id: Id of the organization where the destination workspace is present. Can be C{None}.
            @type dest_org_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: View list.
            @rtype:list
            """
            config["viewIds"] = view_ids
            config["destWorkspaceId"] = dest_workspace_id
            endpoint = self.endpoint + "/views/copy"
            headers = self.request_headers.copy()
            if bool(dest_org_id):
                headers["ZANALYTICS-DEST-ORGID"] = dest_org_id
            response = self.ac.send_api_request("POST", endpoint, config, headers)
            return response["data"]["views"]     

        def enable_domain_access(self):
            """
            Enable workspace to the specified white label domain.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/wlaccess"
            response = self.ac.send_api_request("POST", endpoint, None, self.request_headers)

        def disable_domain_access(self):
            """
            Disable workspace from the specified white label domain.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/wlaccess"
            response = self.ac.send_api_request("DELETE", endpoint, None, self.request_headers)

        def rename_folder(self, folder_id, folder_name, config = {}):
            """
            Rename a specified folder in the workspace.
            @param folder_id: Id of the folder.
            @type folder_id: string
            @param folder_name: New name for the folder.
            @type folder_name: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["folderName"] = folder_name
            endpoint = self.endpoint + "/folders/" + folder_id
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def delete_folder(self, folder_id):
            """
            Delete a specified folder in the workspace.
            @param folder_id: Id of the folder to be deleted.
            @type folder_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/folders/" + folder_id
            self.ac.send_api_request("DELETE", endpoint, None, self.request_headers)

        def get_groups(self):
            """
            Returns list of groups for the specified workspace.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Group list.
            @rtype:list
            """
            endpoint = self.endpoint + "/groups"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["groups"]

        def create_group(self, group_name, email_ids, config = {}):
            """
            Create a group in the specified workspace.
            @param group_name: Name of the group.
            @type group_name: string
            @param email_ids: The email address of the users to be added to the group.
            @type email_ids: list
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Created group id.
            @rtype:string
            """
            config["groupName"] = group_name
            config["emailIds"] = email_ids
            endpoint = self.endpoint + "/groups"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return int(response["data"]["groupId"])    

        def get_group_details(self, group_id):
            """
            Get the details of the specified group.
            @param group_id: Id of the group.
            @type group_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Details of the specified group.
            @rtype:dictionary
            """
            endpoint = self.endpoint + "/groups/" + group_id
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["groups"]    

        def rename_group(self, group_id, group_name, config = {}):
            """
            Rename a specified group.
            @param group_id: Id of the group.
            @type group_id: string
            @param group_name: New name for the group.
            @type group_name: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["groupName"] = group_name
            endpoint = self.endpoint + "/groups/" + group_id
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def delete_group(self, group_id):
            """
            Delete a specified group.
            @param group_id: The id of the group.
            @type group_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/groups/" + group_id
            self.ac.send_api_request("DELETE", endpoint, None, self.request_headers)

        def add_group_members(self, group_id, email_ids, config = {}):
            """
            Add users to the specified group.
            @param group_id: Id of the group.
            @type group_id: string
            @param email_ids: The email address of the users to be added to the group.
            @type email_ids: list
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            endpoint = self.endpoint + "/groups/" + group_id + "/members"
            self.ac.send_api_request("POST", endpoint, config, self.request_headers)

        def remove_group_members(self, group_id, email_ids, config = {}):
            """
            Remove users from the specified group.
            @param group_id: Id of the group.
            @type group_id: string
            @param email_ids: The email address of the users to be removed from the group.
            @type email_ids: list
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            endpoint = self.endpoint + "/groups/" + group_id + "/members"
            self.ac.send_api_request("DELETE", endpoint, config, self.request_headers)
            
        def create_slideshow(self, slide_name, view_ids, config = {}):
            """
            Create a slideshow in the specified workspace.
            @param slide_name: Name of the slideshow to be created.
            @type slide_name: string
            @param view_ids: Ids of the view to be included in the slideshow.
            @type view_ids: list
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Id of the created slideshow.
            @rtype:string
            """
            endpoint = self.endpoint + "/slides"
            config["slideName"] = slide_name
            config["viewIds"] = view_ids
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return int(response["data"]["slideId"]) 

        def update_slideshow(self, slide_id, config = {}):
            """
            Update details of the specified slideshow.
            @param slide_id: The id of the slideshow.
            @type slide_id: string
            @param config - Contains the control configurations.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/slides/" + slide_id
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def delete_slideshow(self, slide_id):
            """
            Delete a specified slideshow in the workspace.
            @param slide_id: Id of the slideshow.
            @type slide_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/slides/" + slide_id
            self.ac.send_api_request("DELETE", endpoint, None, self.request_headers)

        def get_slideshows(self):
            """
            Returns list of slideshows for the specified workspace.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Slideshow list.
            @rtype:list
            """
            endpoint = self.endpoint + "/slides"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["slideshows"]    

        def get_slideshow_url(self, slide_id, config = {}):
            """
            Returns slide URL to access the specified slideshow.
            @param slide_id: Id of the slideshow.
            @type slide_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Slideshow URL.
            @rtype:string
            """
            endpoint = self.endpoint + "/slides/" + slide_id + "/publish"
            response = self.ac.send_api_request("GET", endpoint, config, self.request_headers)
            return response["data"]["slideUrl"]

        def get_slideshow_details(self, slide_id):
            """
            Returns details of the specified slideshow.
            @param slide_id: Id of the slideshow.
            @type slide_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Slideshow details.
            @rtype:dictionary
            """
            endpoint = self.endpoint + "/slides/" + slide_id
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["slideInfo"]   

        def create_variable(self, variable_name, variable_datatype, variable_type, config = {}):
            """
            Create a variable in the workspace.
            @param variable_name: Name of the variable to be created.
            @type variable_name: string
            @param variable_datatype: Datatype of the variable to be created.
            @type variable_datatype: string
            @param variable_type: Type of the variable to be created.
            @type variable_type: string
            @param config: Contains the control parameters.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Id of the created variable.
            @rtype:string
            """
            endpoint = self.endpoint + "/variables"
            config["variableName"] = variable_name
            config["variableDataType"] = variable_datatype
            config["variableType"] = variable_type
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return int(response["data"]["variableId"])

        def update_variable(self, variable_id, variable_name, variable_datatype, variable_type, config = {}):
            """
            Update details of the specified variable in the workspace.
            @param variable_id: Id of the variable.
            @type variable_id: string
            @param variable_name: New name for the variable.
            @type variable_name: string
            @param variable_datatype: New datatype for the variable.
            @type variable_datatype: string
            @param variable_type: New type for the variable.
            @type variable_type: string
            @param config: Contains the control parameters.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/variables/" + variable_id
            config["variableName"] = variable_name
            config["variableDataType"] = variable_datatype
            config["variableType"] = variable_type
            response = self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def delete_variable(self, variable_id):
            """
            Delete the specified variable in the workspace.
            @param variable_id: Id of the variable.
            @type variable_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/variables/" + variable_id
            response = self.ac.send_api_request("DELETE", endpoint, None, self.request_headers)

        def get_variables(self):
            """
            Returns list of variables for the specified workspace.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Variable list.
            @rtype:list
            """
            endpoint = self.endpoint + "/variables"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["variables"]

        def get_variable_details(self, variable_id):
            """
            Returns list of variables for the specified workspace.
            @param variable_id: Id of the variable.
            @type variable_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Variable details.
            @rtype:dictionary
            """
            endpoint = self.endpoint + "/variables/" + variable_id
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]

        def make_default_folder(self, folder_id):
            """
            Make the specified folder as default.
            @param folder_id: Id of the folder.
            @type folder_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/folders/" + folder_id + "/default"
            response = self.ac.send_api_request("PUT", endpoint, None, self.request_headers)

        def get_datasources(self):
            """
            Returns list of datasources for the specified workspace.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Datasource list.
            @rtype:list
            """
            endpoint = self.endpoint + "/datasources"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["dataSources"]

        def sync_data(self, datasource_id, config = {}):
            """
            Initiate data sync for the specified datasource.
            @param datasource_id: Id of the datasource.
            @type datasource_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/datasources/" + datasource_id + "/sync"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)

        def update_datasource_connection(self, datasource_id, config = {}):
            """
            Update connection details for the specified datasource.
            @param datasource_id: Id of the datasource.
            @type datasource_id: string
            @param config: Contains the control parameters.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/datasources/" + datasource_id
            response = self.ac.send_api_request("PUT", endpoint, config, self.request_headers)   

        def get_trash_views(self):
            """
            Initiate data sync for the specified datasource.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Trash view list.
            @rtype:list
            """
            endpoint = self.endpoint + "/trash"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["views"]

        def restore_trash_views(self, view_id, config = {}):
            """
            Restore the specified view from trash.
            @param view_id: Id of the view.
            @type view_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/trash/" + view_id
            response = self.ac.send_api_request("POST", endpoint, None, self.request_headers)

        def delete_trash_views(self, view_id, config = {}):
            """
            Delete the specified view permanently from trash.
            @param view_id: Id of the view.
            @type view_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/trash/" + view_id
            response = self.ac.send_api_request("DELETE", endpoint, None, self.request_headers)

        def change_folder_hierarchy(self, folder_id, hierarchy, config = {}):
            """
            Swaps the hierarchy of a parent folder and a subfolder.
            @param folder_id: Id of the folder.
            @type folder_id: string
            @param hierarchy: New hierarchy for the folder. (0 - Parent; 1 - Child).
            @type hierarchy: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/folders/" + folder_id + "/move";
            config["hierarchy"] = hierarchy
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def change_folder_position(self, folder_id, reference_folder_id, config = {}):
            """
            Place the folder above the reference folder.
            @param folder_id: Id of the folder.
            @type folder_id: string
            @param reference_folder_id: Id of the reference folder.
            @type reference_folder_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/folders/" + folder_id + "/reorder";
            config["referenceFolderId"] = reference_folder_id
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def move_views_to_folder(self, folder_id, view_ids, config = {}):
            """
            Move views to the mentioned folder.
            @param folder_id: Id of the folder.
            @type folder_id: string
            @param view_ids: View ids to be moved.
            @type view_ids: list
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/views/movetofolder";
            config["folderId"] = folder_id
            config["viewIds"] = view_ids
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def export_as_template(self, view_ids, file_path, config = {}):
            """
            Export the mentioned views as templates.
            @param view_ids: Ids of the views to be exported.
            @type view_ids: list
            @param file_path: Path of the file where the data exported to be stored. ( Should be in 'atpt' format )
            @type file_path: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/template/data"
            config["viewIds"] = view_ids
            self.ac.send_export_api_request(endpoint, config, self.request_headers, file_path)

        def get_workspace_users(self):
            """
            Returns list of users for the specified workspace.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: User list.
            @rtype:list
            """
            endpoint = self.endpoint + "/users";
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["users"]

        def add_workspace_users(self, email_ids, role, config = {}):
            """
            Add users to the specified workspace.
            @param email_ids: The email address of the users to be added.
            @type email_ids:list
            @param role: Role of the user to be added.
            @type role:string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            config["role"] = role
            endpoint = self.endpoint + "/users";
            self.ac.send_api_request("POST", endpoint, config, self.request_headers)

        def remove_workspace_users(self, email_ids, config = {}):
            """
            Remove users from the specified workspace.
            @param email_ids: The email address of the users to be removed.
            @type email_ids:list
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            endpoint = self.endpoint + "/users";
            self.ac.send_api_request("DELETE", endpoint, config, self.request_headers)

        def change_workspace_user_status(self, email_ids, operation, config = {}):
            """
            Change users status in the specified workspace.
            @param email_ids: The email address of the users.
            @type email_ids:list
            @param operation: New status for the users ( Values -  activate | deactivate ).
            @type operation:string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            config["operation"] = operation
            endpoint = self.endpoint + "/users/status";
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)  

        def change_workspace_user_role(self, email_ids, role, config = {}):
            """
            Change role for the specified users.
            @param email_ids: The email address of the users.
            @type email_ids:list
            @param role: New role for the users.
            @type role:string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["emailIds"] = email_ids
            config["role"] = role
            endpoint = self.endpoint + "/users/role";
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)


        def get_email_schedules(self):
            """
            Returns list of email schedules available in the specified workspace.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: List of email schedules.
            @rtype: list
            """
            endpoint = self.endpoint + "/emailschedules"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["emailSchedules"]

        def create_email_schedule(self, schedule_name, view_ids, format, email_ids, schedule_details, config={}):
            """
            Create an email schedule in the specified workspace.
            @param schedule_name: Name of the email schedule.
            @type schedule_name: string
            @param view_ids: View ids to be mailed.
            @type view_ids: list
            @param format: The format in which the data has to be mailed.
            @type format: string
            @param email_ids: The recipients' email addresses for sending views.
            @type email_ids: list
            @param schedule_details: Contains schedule frequency, date, and time info.
            @type schedule_details: dictionary
            @param config: Contains any additional control parameters. Can be None.
            @type config: dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Email schedule id.
            @rtype: string
            """
            config["scheduleName"] = schedule_name
            config["viewIds"] = view_ids
            config["exportType"] = format
            config["emailIds"] = email_ids
            config["scheduleDetails"] = schedule_details
            endpoint = self.endpoint + "/emailschedules"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return str(response["data"]["scheduleId"])

        def update_email_schedule(self, schedule_id, config):
            """
            Update configurations of the specified email schedule in the workspace.
            @param schedule_id: Id for the email schedule.
            @type schedule_id: string
            @param config: Contains the control configurations.
            @type config: dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Updated schedule id.
            @rtype: string
            """
            endpoint = self.endpoint + "/emailschedules/" + schedule_id
            response = self.ac.send_api_request("PUT", endpoint, config, self.request_headers)
            return str(response["data"]["scheduleId"])

        def trigger_email_schedule(self, schedule_id):
            """
            Trigger configured email schedules instantly.
            @param schedule_id: Id for the email schedule.
            @type schedule_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/emailschedules/" + schedule_id
            self.ac.send_api_request("POST", endpoint, None, self.request_headers)

        def change_email_schedule_status(self, schedule_id, operation):
            """
            Update email schedule status.
            @param schedule_id: Id for the email schedule.
            @type schedule_id: string
            @param operation: New status for the schedule ( Values -  activate | deactivate )
            @type operation: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/emailschedules/" + schedule_id + "/status"
            config = {"operation": operation}
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def delete_email_schedule(self, schedule_id):
            """
            Delete the specified email schedule in the workspace.
            @param schedule_id: Id for the email schedule.
            @type schedule_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/emailschedules/" + schedule_id
            self.ac.send_api_request("DELETE", endpoint, None, self.request_headers)

        def get_aggregate_formulas(self, config = {}):
            """
            Returns list of all aggregate formulas for the specified workspace.
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Aggregate formula list.
            @rtype:list
            """
            endpoint = self.endpoint + "/aggregateformulas"
            response = self.ac.send_api_request("GET", endpoint, config, self.request_headers)
            return response["data"]["aggregateFormulas"]

        def get_aggregate_formula_dependents(self, formula_id):
            """
            Returns list of all dependent views and formulas for the specified aggregate formula.
            @param formula_id: Id of the aggregate formula
            @type formula_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Dependent details.
            @rtype:dictionary
            """
            endpoint = self.endpoint + "/aggregateformulas/" + formula_id + "/dependents"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]

        def get_aggregate_formula_value(self, formula_id):
            """
            Returns the value of the aggregate formula.
            @param formula_id: Id of the aggregate formula
            @type formula_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Aggregate formula value.
            @rtype:string
            """
            endpoint = self.endpoint + "/aggregateformulas/" + formula_id + "/value"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["formulaValue"]

        def create_report(self, config = {}):
            """
            Create a report in the specified workspace.
            @param config: Contains the control parameters.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Id of the created view.
            @rtype:string
            """
            endpoint = self.endpoint + "/reports"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return int(response["data"]["viewId"])

        def update_report(self, view_id, config = {}):
            """
            Update the design and configuration of the specified report.
            @param view_id: Id of the view.
            @type view_id: string
            @param config: Contains the control parameters.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/reports/" + view_id
            response = self.ac.send_api_request("PUT", endpoint, config, self.request_headers)


    class ViewAPI:
        """
        ViewAPI contains view level operations.
        """
        def __init__(self, ac, org_id, workspace_id, view_id):
            self.ac = ac
            self.endpoint = "/restapi/v2/workspaces/" + workspace_id + "/views/" + view_id
            self.request_headers = {}
            self.request_headers["ZANALYTICS-ORGID"] = org_id

        def rename(self, view_name, config = {}):
            """
            Rename a specified view in the workspace.
            @param view_name: New name of the view.
            @type view_name: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["viewName"] = view_name
            response = self.ac.send_api_request("PUT", self.endpoint, config, self.request_headers)

        def delete(self, config = {}):
            """
            Delete a specified view in the workspace.
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            response = self.ac.send_api_request("DELETE", self.endpoint, config, self.request_headers)

        def save_as(self, new_view_name, config = {}):
            """
            Copy a specified view within the workspace.
            @param new_view_name: The name of the new view.
            @type new_view_name: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Created view id.
            @rtype:string
            """
            config["viewName"] = new_view_name
            endpoint = self.endpoint + "/saveas"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return int(response["data"]["viewId"])
            
        def copy_formulas(self, formula_names, dest_workspace_id, config = {}, dest_org_id = None):
            """
            Copy the specified formulas from one table to another within the workspace or across workspaces.
            @param formula_names: The name of the formula columns to be copied.
            @type formula_names: list
            @param dest_workspace_id: The ID of the destination workspace.
            @type dest_workspace_id: string
            @param dest_org_id: Id of the organization where the destination workspace is present. Can be C{None}.
            @type dest_org_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["formulaColumnNames"] = formula_names
            config["destWorkspaceId"] = dest_workspace_id
            endpoint = self.endpoint + "/formulas/copy"
            headers = self.request_headers.copy()
            if bool(dest_org_id):
                headers["ZANALYTICS-DEST-ORGID"] = dest_org_id
            self.ac.send_api_request("POST", endpoint, config, headers)  
            
        def add_favorite(self):
            """
            Adds a specified view as favorite.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/favorite"
            response = self.ac.send_api_request("POST", endpoint, None, self.request_headers)

        def remove_favorite(self):
            """
            Remove a specified view from favorite.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/favorite"
            response = self.ac.send_api_request("DELETE", endpoint, None, self.request_headers)                 

        def create_similar_views(self, ref_view_id, folder_id, config = {}):
            """
            Create reports for the specified table based on the reference table.
            @param ref_view_id: The ID of the reference view.
            @type ref_view_id: string
            @param folder_id: The folder id where the views to be saved.
            @type folder_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["referenceViewId"] = ref_view_id
            config["folderId"] = folder_id
            endpoint = self.endpoint + "/similarviews"
            self.ac.send_api_request("POST", endpoint, config, self.request_headers)

        def auto_analyse(self, config = {}):
            """
            Auto generate reports for the specified table.
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/autoanalyse"
            self.ac.send_api_request("POST", endpoint, config, self.request_headers)

        def get_my_permissions(self):
            """
            Returns permissions for the specified view.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Permission details.
            @rtype:dictionary
            """
            endpoint = self.endpoint + "/share/userpermissions"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["permissions"]

        def get_view_url(self, config = {}):
            """
            Returns the URL to access the specified view.
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: View URL.
            @rtype:string
            """
            endpoint = self.endpoint + "/publish"
            response = self.ac.send_api_request("GET", endpoint, config, self.request_headers)
            return response["data"]["viewUrl"]

        def get_embed_url(self, config = {}):
            """
            Returns embed URL to access the specified view.
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Embed URL.
            @rtype:string
            """
            endpoint = self.endpoint + "/publish/embed"
            response = self.ac.send_api_request("GET", endpoint, config, self.request_headers)
            return response["data"]["embedUrl"]

        def get_private_url(self, config = {}):
            """
            Returns private URL to access the specified view.
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Private URL.
            @rtype:string
            """
            endpoint = self.endpoint + "/publish/privatelink"
            response = self.ac.send_api_request("GET", endpoint, config, self.request_headers)
            return response["data"]["privateUrl"]
            
        def create_private_url(self, config = {}):
            """
            Create a private URL for the specified view.
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Private URL.
            @rtype:string
            """
            endpoint = self.endpoint + "/publish/privatelink"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return response["data"]["privateUrl"]

        def remove_private_access(self):
            """
            Remove private link access for the specified view.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/publish/privatelink"
            response = self.ac.send_api_request("DELETE", endpoint, None, self.request_headers)

        def make_view_public(self, config = {}):
            """
            Make the specified view publically accessible.
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Public URL.
            @rtype:string
            """
            endpoint = self.endpoint + "/publish/public"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return response["data"]["publicUrl"]

        def remove_public_access(self):
            """
            Remove public access for the specified view.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            response = endpoint = self.endpoint + "/publish/public"
            self.ac.send_api_request("DELETE", endpoint, None, self.request_headers)

        def get_publish_configurations(self):
            """
            Returns publish configurations for the specified view.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Publish details.
            @rtype:dictionary
            """
            endpoint = self.endpoint + "/publish/config"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]

        def update_publish_configurations(self, config = {}):
            """
            Update publish configurations for the specified view.
            @param config: Contains the control parameters.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/publish/config"
            response = self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def add_column(self, column_name, data_type, config = {}):
            """
            Add a column in the specified table.
            @param column_name: The name of the column.
            @type column_name: string
            @param data_type: The data-type of the column.
            @type data_type: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Created column id.
            @rtype:string
            """
            config["columnName"] = column_name
            config["dataType"] = data_type
            endpoint = self.endpoint + "/columns"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return int(response["data"]["columnId"])

        def hide_columns(self, column_ids):
            """
            Hide the specified columns in the table.
            @param column_ids: Ids of the columns to be hidden.
            @type column_ids: list
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config = {}
            config["columnIds"] = column_ids
            endpoint = self.endpoint + "/columns/hide"
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def show_columns(self, column_ids):
            """
            Show the specified hidden columns in the table.
            @param column_ids: Ids of the columns to be shown.
            @type column_ids: list
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config = {}
            config["columnIds"] = column_ids
            endpoint = self.endpoint + "/columns/show"
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def add_row(self, column_values, config = {}):
            """
            Add a single row in the specified table.
            @param column_values: Contains the values for the row. The column names are the key.
            @type column_values: dictionary
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Column Names and Added Row Values.
            @rtype:dictionary
            """
            config["columns"] = column_values
            endpoint = self.endpoint + "/rows"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return response["data"]

        def update_row(self, column_values, criteria, config = {}):
            """
            Update rows in the specified table.
            @param column_values: Contains the values for the row. The column names are the key.
            @type column_values: dictionary
            @param criteria: The criteria to be applied for updating data. Only rows matching the criteria will be updated. Should be null for update all rows.
            @type criteria: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Updated Columns List and Updated Rows Count.
            @rtype:dictionary
            """
            config["columns"] = column_values
            if criteria != None:
                config["criteria"] = criteria
            endpoint = self.endpoint + "/rows"    
            response = self.ac.send_api_request("PUT", endpoint, config, self.request_headers)
            return response["data"]

        def delete_row(self, criteria, config = {}):
            """
            Delete rows in the specified table.
            @param criteria: The criteria to be applied for deleting data. Only rows matching the criteria will be deleted. Should be null for delete all rows.
            @type criteria: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Deleted rows details.
            @rtype:string
            """
            if criteria != None:
                config["criteria"] = criteria
            endpoint = self.endpoint + "/rows"
            response = self.ac.send_api_request("DELETE", endpoint, config, self.request_headers)
            return response["data"]["deletedRows"]

        def rename_column(self, column_id, column_name, config = {}):
            """
            Rename a specified column in the table.
            @param column_id: Id of the column.
            @type column_id: string
            @param column_name: New name for the column.
            @type column_name: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["columnName"] = column_name
            endpoint = self.endpoint + "/columns/" + column_id
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def delete_column(self, column_id, config = {}):
            """
            Delete a specified column in the table.
            @param column_id: Id of the column.
            @type column_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/columns/" + column_id
            self.ac.send_api_request("DELETE", endpoint, config, self.request_headers)

        def add_lookup(self, column_id, ref_view_id, ref_column_id, config = {}):
            """
            Add a lookup in the specified child table.
            @param column_id: Id of the column.
            @type column_id: string
            @param ref_view_id: The id of the table contains the parent column.
            @type ref_view_id: string
            @param ref_column_id: The id of the parent column.
            @type ref_column_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            config["referenceViewId"] = ref_view_id;
            config["referenceColumnId"] = ref_column_id
            endpoint = self.endpoint + "/columns/" + column_id + "/lookup"
            self.ac.send_api_request("POST", endpoint, config, self.request_headers)

        def remove_lookup(self, column_id, config = {}):
            """
            Remove the lookup for the specified column in the table.
            @param column_id: Id of the column.
            @type column_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/columns/" + column_id + "/lookup"
            self.ac.send_api_request("DELETE", endpoint, config, self.request_headers)

        def auto_analyse_column(self, column_id, config = {}):
            """
            Auto generate reports for the specified column.
            @param column_id: Id of the column.
            @type column_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/columns/" + column_id + "/autoanalyse"
            self.ac.send_api_request("POST", endpoint, config, self.request_headers)    

        def refetch_data(self, config = {}):
            """
            Sync data from available datasource for the specified view.
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/sync"
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)

        def get_last_import_details(self):
            """
            Returns last import details of the specified view.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Last import details.
            @rtype:dictionary
            """
            endpoint = self.endpoint + "/importdetails"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]

        def get_formula_columns(self):
            """
            Returns list of all formula columns for the specified table.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Formula column list.
            @rtype:list
            """
            endpoint = self.endpoint + "/formulacolumns"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["formulaColumns"]

        def add_formula_column(self, formula_name, expression, config = {}):
            """
            Add a formula column in the specified table.
            @param formula_name: Name of the formula column to be created.
            @type formula_name: string
            @param expression: Formula expression.
            @type expression: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Created formula id.
            @rtype:string
            """
            endpoint = self.endpoint + "/formulacolumns"
            config["formulaName"] = formula_name;
            config["expression"] = expression;
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return response["data"]["formulaId"]

        def edit_formula_column(self, formula_id, expression, config = {}):
            """
            Edit the specified formula column.
            @param formula_id: Id of the formula column to be updated.
            @type formula_id: string
            @param expression: Formula expression.
            @type expression: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/formulacolumns/" + formula_id
            config["expression"] = expression;
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def delete_formula_column(self, formula_id, config = {}):
            """
            Delete the specified formula column.
            @param formula_id: Id of the formula column to be deleted.
            @type formula_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/formulacolumns/" + formula_id
            self.ac.send_api_request("DELETE", endpoint, config, self.request_headers)

        def get_aggregate_formulas(self):
            """
            Returns list of all aggregate formulas for the specified table.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Aggregate Formula list.
            @rtype:list
            """
            endpoint = self.endpoint + "/aggregateformulas"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["aggregateFormulas"]

        def add_aggregate_formula(self, formula_name, expression, config = {}):
            """
            Add an aggregate formula in the specified table.
            @param formula_name: Name of the aggregate formula to be created.
            @type formula_name: string
            @param expression: Formula expression.
            @type expression: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Created formula id.
            @rtype:string
            """
            endpoint = self.endpoint + "/aggregateformulas"
            config["formulaName"] = formula_name;
            config["expression"] = expression;
            response = self.ac.send_api_request("POST", endpoint, config, self.request_headers)
            return response["data"]["formulaId"]

        def edit_aggregate_formula(self, formula_id, expression, config = {}):
            """
            Edit the specified aggregate formula.
            @param formula_id: Id of the aggregate formula to be updated.
            @type formula_id: string
            @param expression: Formula expression.
            @type expression: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/aggregateformulas/" + formula_id
            config["expression"] = expression;
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)

        def delete_aggregate_formula(self, formula_id, config = {}):
            """
            Delete the specified aggregate formula.
            @param formula_id: Id of the aggregate formula to be deleted.
            @type formula_id: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/aggregateformulas/" + formula_id
            self.ac.send_api_request("DELETE", endpoint, config, self.request_headers)

        def get_view_dependents(self):
            """
            Returns list of dependents views for the specified view.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Dependent view list.
            @rtype:list
            """
            endpoint = self.endpoint + "/dependents"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]["views"]

        def get_column_dependents(self, column_id):
            """
            Returns list of dependents views and formulas for the specified column.
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return: Dependent details.
            @rtype:dictionary
            """
            endpoint = self.endpoint + "/columns/" + column_id + "/dependents"
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]

        def update_shared_details(self, config = {}):
            """
            Update shared details of the specified view.
            @param config: Contains the control parameters.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/share"
            self.ac.send_api_request("PUT", endpoint, config, self.request_headers)


    class BulkAPI:
        """
        BulkAPI contains data operations.
        """
        def __init__(self, ac, org_id, workspace_id):
            self.ac = ac
            self.endpoint = "/restapi/v2/workspaces/" + workspace_id
            self.bulk_endpoint = "/restapi/v2/bulk/workspaces/" + workspace_id
            self.request_headers = {}
            self.request_headers["ZANALYTICS-ORGID"] = org_id

        def import_data_in_new_table(self, table_name, file_type, auto_identify, file_path, config = {}):
            """
            Create a new table and import the data contained in the mentioned file into the created table.
            @param table_name: Name of the new table to be created.
            @type table_name: string
            @param file_type: Type of the file to be imported.
            @type file_type: string
            @param auto_identify: Used to specify whether to auto identify the CSV format. Allowable values - true/false.
            @type auto_identify: string
            @param file_path: Path of the file to be imported.
            @type file_path: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return Import result
            @rtype:dictionary
            """
            endpoint = self.endpoint + "/data"
            config["tableName"] = table_name
            config["fileType"] = file_type
            config["autoIdentify"] = auto_identify
            response = self.ac.send_import_api_request(endpoint, config, self.request_headers, file_path)
            return response["data"]

        def import_data_in_new_table_as_batches(self, table_name, auto_identify, file_path, batch_size,
                                                config={}, tool_config={}):
            """
            Create a new table and import the data contained in the mentioned file into the created table.
            @param table_name: Name of the new table to be created.
            @type table_name: string
            @param auto_identify: Used to specify whether to auto identify the CSV format. Allowable values - true/false.
            @type auto_identify: string
            @param file_path: Path of the file to be imported.
            @type file_path: string
            @param batch_size: Number of lines per batch.
            @type batch_size:int
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @param tool_config: Contains any additional control parameters for the library. Can be C{None}.
            @type tool_config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return Import job id
            @rtype:string
            """
            endpoint = self.bulk_endpoint + "/data/batch"
            config["tableName"] = table_name
            config["autoIdentify"] = auto_identify
            response = self.ac.send_batch_import_api_request(endpoint, config, self.request_headers, file_path,
                                                             batch_size, tool_config)
            return response["data"]["jobId"]

        def import_raw_data_in_new_table(self, table_name, file_type, auto_identify, data, config={}):
            """
            Create a new table and import the raw data provided into the created table.
            @param table_name: Name of the new table to be created.
            @type table_name: string
            @param file_type: Type of the file to be imported.
            @type file_type: string
            @param auto_identify: Used to specify whether to auto identify the CSV format. Allowable values - true/false.
            @type auto_identify: string
            @param data: Raw data to be imported.
            @type data: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return Import result
            @rtype:dictionary
            """
            endpoint = self.endpoint + "/data"
            config["tableName"] = table_name
            config["fileType"] = file_type
            config["autoIdentify"] = auto_identify
            response = self.ac.send_import_api_request(endpoint, config, self.request_headers, None, data)
            return response["data"]    

        def import_data(self, view_id, import_type, file_type, auto_identify, file_path, config = {}):
            """
            Import the data contained in the mentioned file into the table.
            @param view_id: Id of the view where the data to be imported.
            @type view_id: string
            @param import_type: The type of import. Can be one of - append, truncateadd, updateadd.
            @type import_type: string
            @param file_type: Type of the file to be imported.
            @type file_type: string
            @param auto_identify: Used to specify whether to auto identify the CSV format. Allowable values - true/false.
            @type auto_identify: string
            @param file_path: Path of the file to be imported.
            @type file_path: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return Import result
            @rtype:dictionary
            """
            endpoint = self.endpoint + "/views/" + view_id + "/data"
            config["fileType"] = file_type
            config["autoIdentify"] = auto_identify
            config["importType"] = import_type
            response = self.ac.send_import_api_request(endpoint, config, self.request_headers, file_path)
            return response["data"] 

        def import_raw_data(self, view_id, import_type, file_type, auto_identify, data, config = {}):
            """
            Import the raw data provided into the table.
            @param view_id: Id of the view where the data to be imported.
            @type view_id: string
            @param import_type: The type of import. Can be one of - append, truncateadd, updateadd.
            @type import_type: string
            @param file_type: Type of the file to be imported.
            @type file_type: string
            @param auto_identify: Used to specify whether to auto identify the CSV format. Allowable values - true/false.
            @type auto_identify: string
            @param data: Raw data to be imported.
            @type data: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return Import result
            @rtype:dictionary
            """
            endpoint = self.endpoint + "/views/" + view_id + "/data"
            config["fileType"] = file_type
            config["autoIdentify"] = auto_identify
            config["importType"] = import_type
            response = self.ac.send_import_api_request(endpoint, config, self.request_headers, None, data)
            return response["data"]       

        def import_bulk_data_in_new_table(self, table_name, file_type, auto_identify, file_path, config = {}):
            """
            Asynchronously create a new table and import the data contained in the mentioned file into the created table.
            @param table_name: Name of the new table to be created.
            @type table_name: string
            @param file_type: Type of the file to be imported.
            @type file_type: string
            @param auto_identify: Used to specify whether to auto identify the CSV format. Allowable values - true/false.
            @type auto_identify: string
            @param file_path: Path of the file to be imported.
            @type file_path: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return Import job id
            @rtype:string
            """
            endpoint = self.bulk_endpoint + "/data"
            config["tableName"] = table_name
            config["fileType"] = file_type
            config["autoIdentify"] = auto_identify
            response = self.ac.send_import_api_request(endpoint, config, self.request_headers, file_path)
            return response["data"]["jobId"]  

        def import_bulk_data(self, view_id, import_type, file_type, auto_identify, file_path, config = {}):
            """
            Asynchronously import the data contained in the mentioned file into the table.
            @param view_id: Id of the view where the data to be imported.
            @type view_id: string
            @param import_type: The type of import. Can be one of - append, truncateadd, updateadd.
            @type import_type: string
            @param file_type: Type of the file to be imported.
            @type file_type: string
            @param auto_identify: Used to specify whether to auto identify the CSV format. Allowable values - true/false.
            @type auto_identify: string
            @param file_path: Path of the file to be imported.
            @type file_path: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return Import job id
            @rtype:string
            """
            endpoint = self.bulk_endpoint + "/views/" + view_id + "/data"
            config["fileType"] = file_type
            config["autoIdentify"] = auto_identify
            config["importType"] = import_type
            response = self.ac.send_import_api_request(endpoint, config, self.request_headers, file_path)
            return response["data"]["jobId"]

        def import_data_as_batches(self, view_id, import_type, auto_identify, file_path, batch_size,
                                                config={}, tool_config={}):
            """
            Asynchronously import the data contained in the mentioned file into the table.
            @param view_id: Id of the view where the data to be imported.
            @type view_id: string
            @param import_type: The type of import. Can be one of - append, truncateadd, updateadd.
            @type import_type: string
            @param auto_identify: Used to specify whether to auto identify the CSV format. Allowable values - true/false.
            @type auto_identify: string
            @param file_path: Path of the file to be imported.
            @type file_path: string
            @param batch_size: Number of lines per batch.
            @type batch_size:int
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @param tool_config: Contains any additional control parameters for the library. Can be C{None}.
            @type tool_config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return Import job id
            @rtype:string
            """
            endpoint = self.bulk_endpoint + "/views/" + view_id + "/data/batch"
            config["importType"] = import_type
            config["autoIdentify"] = auto_identify
            response = self.ac.send_batch_import_api_request(endpoint, config, self.request_headers, file_path,
                                                             batch_size, tool_config)
            return response["data"]["jobId"]

        def get_import_job_details(self, job_id):
            """
            Returns the details of the import job.
            @param job_id: Id of the job.
            @type job_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return Import job details
            @rtype:dictionary
            """
            endpoint = self.bulk_endpoint + "/importjobs/" + job_id
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]     

        def export_data(self, view_id, response_format, file_path, config = {}):
            """
            Export the mentioned table (or) view data.
            @param view_id: Id of the view to be exported.
            @type view_id: string
            @param response_format: The format in which the data is to be exported.
            @type response_format: string
            @param file_path: Path of the file where the data exported to be stored.
            @type file_path: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.endpoint + "/views/" + view_id + "/data"
            config["responseFormat"] = response_format
            self.ac.send_export_api_request(endpoint, config, self.request_headers, file_path)

        def initiate_bulk_export(self, view_id, response_format, config = {}):
            """
            Initiate asynchronous export for the mentioned table (or) view data.
            @param view_id: Id of the view to be exported.
            @type view_id: string
            @param response_format: The format in which the data is to be exported.
            @type response_format: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return Export job id
            @rtype:string
            """
            endpoint = self.bulk_endpoint + "/views/" + view_id + "/data"
            config["responseFormat"] = response_format
            response = self.ac.send_api_request("GET", endpoint, config, self.request_headers)
            return response["data"]["jobId"]

        def initiate_bulk_export_using_sql(self, sql_query, response_format, config = {}):
            """
            Initiate asynchronous export with the given SQL Query.
            @param sql_query: SQL Query.
            @type sql_query: string
            @param response_format: The format in which the data is to be exported.
            @type response_format: string
            @param config: Contains any additional control parameters. Can be C{None}.
            @type config:dictionary
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return Export job id
            @rtype:string
            """
            endpoint = self.bulk_endpoint + "/data"
            config["responseFormat"] = response_format
            config["sqlQuery"] = sql_query
            response = self.ac.send_api_request("GET", endpoint, config, self.request_headers)
            return response["data"]["jobId"]   

        def get_export_job_details(self, job_id):
            """
            Returns the details of the export job.
            @param job_id: Id of the export job.
            @type job_id: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            @return Export job details
            @rtype:dictionary
            """
            endpoint = self.bulk_endpoint + "/exportjobs/" + job_id
            response = self.ac.send_api_request("GET", endpoint, None, self.request_headers)
            return response["data"]

        def export_bulk_data(self, job_id, file_path):
            """
            Download the exported data for the mentioned job id.
            @param job_id: Id of the job to be exported.
            @type job_id: string
            @param file_path: Path of the file where the data exported to be stored.
            @type file_path: string
            @raise ServerError: If the server has received the request but did not process the request due to some error.
            @raise ParseError: If the server has responded but client was not able to parse the response.
            """
            endpoint = self.bulk_endpoint + "/exportjobs/" + job_id + "/data"
            self.ac.send_export_api_request(endpoint, None, self.request_headers, file_path)                 


    def set_proxy(self, proxy_host, proxy_port, proxy_user_name, proxy_password):
        """
        Internal method to handle proxy details.
        """
        self.proxy = True
        self.proxy_host = proxy_host
        self.proxy_port = proxy_port
        self.proxy_user_name = proxy_user_name
        self.proxy_password = proxy_password

    def send_batch_import_api_request(self, request_url, config, request_headers, file_path, batch_size, tool_config):
        if not self.auth.is_remote and self.auth.get_access_token() is None:
            self.regenerate_analytics_oauth_token()

        file_header = open(file_path, 'r').readline()
        file_content = open(file_path, 'r').readlines()
        file_content.__delitem__(0)
        total_lines = len(file_content)
        total_batch_count = math.ceil(total_lines / batch_size)
        config["batchKey"] = "start"
        request_url = self.analytics_server_url + request_url

        for i in range(total_batch_count):
            batch = ("".join(file_content[batch_size * i:batch_size + (i * batch_size)]))
            batch_file = StringIO( file_header + batch )
            files = {'FILE': batch_file}

            config["isLastBatch"] = "true" if (i == (total_batch_count - 1)) else "false"
            config_data = "CONFIG=" + urllib.parse.quote_plus(json.dumps(config))

            resp_obj = self.submit_import_request(request_url, config_data, request_headers, self.auth.get_access_token(), files)

            if not (str(resp_obj.status_code).startswith("2")):
                if not self.auth.is_remote and self.is_oauth_expired(resp_obj):
                    self.regenerate_analytics_oauth_token()
                    batch_file.seek(0)
                    resp_obj = self.submit_import_request(request_url, config_data, request_headers, self.auth.get_access_token(),
                                                          files)
                    if not (str(resp_obj.status_code).startswith("2")):
                        raise ServerError(resp_obj.resp_content, False)
                else:
                    raise ServerError(resp_obj.resp_content, False)

            response = resp_obj.resp_content
            response = json.loads(response)
            config["batchKey"] = response["data"]["batchKey"]
            time.sleep(2)

        return response

    def send_import_api_request(self, request_url, config, request_headers, file_path, data=None):
        """
        Internal method to handle HTTP request.
        """
        if not self.auth.is_remote and self.auth.get_access_token() == None:
            self.regenerate_analytics_oauth_token()

        request_url = self.analytics_server_url + request_url
        config_data = None
        if bool(config):
            config_data = "CONFIG=" + urllib.parse.quote_plus(json.dumps(config))

        if bool(data):
            if(bool(config_data)):
                config_data += "&"
            else:
                config_data = ""  

            config_data += "DATA=" + urllib.parse.quote_plus(json.dumps(data)) 
            resp_obj = self.submit_import_request(request_url, config_data, request_headers, self.auth.get_access_token())
        else:
            files = {'FILE': open(file_path,'rb')}
            resp_obj = self.submit_import_request(request_url, config_data, request_headers, self.auth.get_access_token(), files)    
        

        if not (str(resp_obj.status_code).startswith("2")):
            if not self.auth.is_remote and (self.is_oauth_expired(resp_obj)):
                self.regenerate_analytics_oauth_token()
                if bool(data):
                    resp_obj = self.submit_import_request(request_url, config_data, request_headers, self.auth.get_access_token())
                else:
                    files['FILE'].seek(0)
                    resp_obj = self.submit_import_request(request_url, config_data, request_headers, self.auth.get_access_token(), files)
                if not (str(resp_obj.status_code).startswith("2")):
                    raise ServerError(resp_obj.resp_content, False)
            else:
                raise ServerError(resp_obj.resp_content, False)
        
        response = resp_obj.resp_content
        response = json.loads(response)
        return response


    def submit_import_request(self, request_url, parameters, request_headers = {}, access_token = None, files = None):
        """
        Internal method to send request to server.
        """
        try:
            if request_headers == None:
                request_headers = {}

            if access_token != None:
                request_headers["Authorization"] = "Zoho-oauthtoken " + access_token

            request_headers["User-Agent"] = "zoho-analytics-mcp-server"
            
            req_obj = req_obj = requests.Session()
            if self.proxy:
                proxy_details = {
                    "http" : "http://" + self.proxy_host + ":" + self.proxy_port,
                    "https": "http://" + self.proxy_host + ":" + self.proxy_port
                }
                req_obj.proxies = proxy_details
                if self.proxy_user_name != None and self.proxy_password != None:
                    proxy_auth_details = HTTPProxyDigestAuth(self.proxy_user_name, self.proxy_password)
                    req_obj.auth = proxy_auth_details

            if bool(files):
                resp_obj = req_obj.post(request_url, params = parameters, files = files, headers = request_headers)
            else:
                resp_obj = req_obj.post(request_url, params = parameters, headers = request_headers)   
            
            resp_obj = response_obj(resp_obj)
        except Exception as ex:
            resp_obj = response_obj(ex)
        
        return resp_obj    

    def send_export_api_request(self, request_url, config, request_headers, file_path):
        """
        Internal method to handle HTTP request.
        """
        file = open(file_path,"wb")

        if not self.auth.is_remote and self.auth.get_access_token() == None:
            self.regenerate_analytics_oauth_token()

        request_url = self.analytics_server_url + request_url
        config_data = None
        if bool(config):
            config_data = "CONFIG=" + urllib.parse.quote_plus(json.dumps(config))

        resp_obj = self.submit_export_request(request_url, config_data, request_headers, self.auth.get_access_token())

        if not (str(resp_obj.status_code).startswith("2")):
            resp_obj = response_obj(resp_obj)
            if not self.auth.is_remote and (self.is_oauth_expired(resp_obj)):
                self.regenerate_analytics_oauth_token()
                resp_obj = self.submit_export_request(request_url, config_data, request_headers, self.auth.get_access_token())
                if not (str(resp_obj.status_code).startswith("2")):
                    raise ServerError(resp_obj.resp_content, False)
            else:
                raise ServerError(resp_obj.resp_content, False)

        file.write(resp_obj.content)
        file.close()
        return


    def submit_export_request(self, request_url, parameters, request_headers = {}, access_token = None):
        """
        Internal method to send request to server.
        """
        try:
            if request_headers == None:
                request_headers = {}

            if access_token != None:
                request_headers["Authorization"] = "Zoho-oauthtoken " + access_token

            request_headers["User-Agent"] = "zoho-analytics-mcp-server"
            
            req_obj = req_obj = requests.Session()
            if self.proxy:
                proxy_details = {
                    "http" : "http://" + self.proxy_host + ":" + self.proxy_port,
                    "https": "http://" + self.proxy_host + ":" + self.proxy_port
                }
                req_obj.proxies = proxy_details
                if self.proxy_user_name != None and self.proxy_password != None:
                    proxy_auth_details = HTTPProxyDigestAuth(self.proxy_user_name, self.proxy_password)
                    req_obj.auth = proxy_auth_details

            resp_obj = req_obj.get(request_url, params = parameters, headers = request_headers)
            
        except Exception as ex:
            resp_obj = response_obj(ex)
        
        return resp_obj    

    def send_api_request(self, request_method, request_url, config, request_headers, is_json_response = True):
        """
        Internal method to handle HTTP request.
        """
        if not self.auth.is_remote and self.auth.get_access_token() == None:
            self.regenerate_analytics_oauth_token()
            
        request_url = self.analytics_server_url + request_url
        config_data = None
        if bool(config):
            config_data = "CONFIG=" + urllib.parse.quote_plus(json.dumps(config))

        resp_obj = self.submit_request(request_method, request_url, config_data, request_headers, self.auth.get_access_token())

        if not (str(resp_obj.status_code).startswith("2")):
            if not self.auth.is_remote and (self.is_oauth_expired(resp_obj)):
                self.regenerate_analytics_oauth_token()
                resp_obj = self.submit_request(request_method, request_url, config_data, request_headers, self.auth.get_access_token())
                if not (str(resp_obj.status_code).startswith("2")):
                    raise ServerError(resp_obj.resp_content, False)
            else:
                raise ServerError(resp_obj.resp_content, False)
        
        #API success - No response case
        if (str(resp_obj.status_code) != "200"):
            return

        response = resp_obj.resp_content
        if is_json_response:
            response = json.loads(response)
        return response


    def submit_request(self, request_method, request_url, parameters, request_headers = {}, access_token = None):
        """
        Internal method to send request to server.
        """
        try:
            if request_headers == None:
                request_headers = {}

            if access_token != None:
                request_headers["Authorization"] = "Zoho-oauthtoken " + access_token

            request_headers["User-Agent"] = "zoho-analytics-mcp-server"

            req_obj = req_obj = requests.Session()
            if self.proxy:
                proxy_details = {
                    "http" : "http://" + self.proxy_host + ":" + self.proxy_port,
                    "https": "http://" + self.proxy_host + ":" + self.proxy_port
                }
                req_obj.proxies = proxy_details
                if self.proxy_user_name != None and self.proxy_password != None:
                    proxy_auth_details = HTTPProxyDigestAuth(self.proxy_user_name, self.proxy_password)
                    req_obj.auth = proxy_auth_details

            resp_obj = None

            if request_method == "GET":
                resp_obj = req_obj.get(request_url, params = parameters, headers = request_headers)
            elif request_method == "POST":
                resp_obj = req_obj.post(request_url, params = parameters, headers = request_headers)
            elif request_method == "PUT":
                resp_obj = req_obj.put(request_url, params = parameters, headers = request_headers)
            elif request_method == "DELETE":
                resp_obj = req_obj.delete(request_url, params = parameters, headers = request_headers)
            
            resp_obj = response_obj(resp_obj)
        except Exception as ex:
            resp_obj = response_obj(ex)
        
        return resp_obj

    def get_request_obj(self):
        """
        Internal method for getting OAuth token.
        """
        req_obj = requests.Session()
            
        if self.proxy:
            proxy_details = {
                "http" : "http://" + self.proxy_host + ":" + self.proxy_port,
                "https": "http://" + self.proxy_host + ":" + self.proxy_port
            }
            req_obj.proxies = proxy_details
            if self.proxy_user_name != None and self.proxy_password != None:
                proxy_auth_details = HTTPProxyDigestAuth(self.proxy_user_name, self.proxy_password)
                req_obj.auth = proxy_auth_details
        return req_obj


    def is_oauth_expired(self, resp_obj):
        """
        Internal method to check whether the accesstoken expired or not.
        """
        try:
            resp_content = json.loads(resp_obj.resp_content)
            err_code = resp_content["data"]["errorCode"]
            return err_code == 8535
        except Exception:
                return False


    def regenerate_analytics_oauth_token(self):
        """
        Internal method for getting OAuth token.
        """
        oauth_params = {}
        oauth_params["client_id"] = self.auth.client_id
        oauth_params["client_secret"] = self.auth.client_secret
        oauth_params["refresh_token"] = self.auth.refresh_token
        oauth_params["grant_type"] = "refresh_token"
        oauth_params = urllib.parse.urlencode(oauth_params) #.encode(self.COMMON_ENCODE_CHAR)
        req_url = self.accounts_server_url + "/oauth/v2/token"
        oauth_resp_obj = self.submit_request("POST", req_url, oauth_params)

        if(oauth_resp_obj.status_code == 200):
            oauth_json_resp = json.loads(oauth_resp_obj.resp_content)
            if("access_token" in oauth_json_resp):
                self.auth.set_access_token(oauth_json_resp["access_token"])
                return

        raise ServerError(oauth_resp_obj.resp_content, True)


class response_obj:
    """
    Internal class.
    """
    def __init__(self, resp_obj):
        self.resp_content = resp_obj.text
        self.status_code = resp_obj.status_code
        self.headers = resp_obj.headers


class ServerError(Exception):
    """
    ServerError is thrown if the analytics server has received the request but did not process the
    request due to some error. For example if authorization failure.
    """
    
    def __init__(self, response, is_IAM_Error):
        self.errorCode = 0
        self.message = response

        try:
            error_data = json.loads(response)
            if is_IAM_Error :
                self.message = "Exception while generating oauth token. Response - " + response
            else:
                self.errorCode = error_data["data"]["errorCode"]
                self.message = error_data["data"]["errorMessage"]
        except Exception as inst :
            self.parseError = inst

    def __str__(self):
        return repr(self.message)


class ParseError(Exception):
    """
    ParseError is thrown if the server has responded but client was not able to parse the response.
    Possible reasons could be version mismatch.The client might have to be updated to a newer version.
    """
    def __init__(self, responseContent, message, origExcep):
        self.responseContent= responseContent #: The complete response content as sent by the server.
        self.message=message #: The message describing the error.
        self.origExcep= origExcep #: The original exception that occurred during parsing(Can be C{None}).

    def __str__(self):
        return repr(self.message)
