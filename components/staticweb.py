import mimetypes
import os
from typing import Optional

import pulumi
from pulumi_azure_native import resources, storage


# A component that encapsulates creating an Azure hosted static website.
class AzureStaticWebsite(pulumi.ComponentResource):
    """
    An Azure Static Website component resource.
    Uploads the contents of a local directory to an Azure Storage Account configured for static website hosting.
    """

    def __init__(
        self,
        name: str,
        site_path: str,
        index_document: str = "index.html",
        error_document404_path: Optional[str] = None,
        opts=None,
    ):
        super().__init__("quickstart:index:AzureStaticWebsite", name, {"site_path": site_path}, opts)

        # Create a resource group
        resource_group = resources.ResourceGroup(
            f"{name}-rg",
            opts=pulumi.ResourceOptions(parent=self),
        )

        # Create a storage account
        storage_account = storage.StorageAccount(
            f"{name}-sa",
            resource_group_name=resource_group.name,
            kind=storage.Kind.STORAGE_V2,
            sku={
                "name": storage.SkuName.STANDARD_LRS,
            },
            opts=pulumi.ResourceOptions(parent=self),
        )

        # Enable static website support
        static_website = storage.StorageAccountStaticWebsite(
            f"{name}-static-website",
            account_name=storage_account.name,
            resource_group_name=resource_group.name,
            index_document=index_document,
            error_document404_path=error_document404_path,
            opts=pulumi.ResourceOptions(parent=self),
        )

        # Upload files from the site_path
        if os.path.isdir(site_path):
            for root, _, files in os.walk(site_path):
                for file_name in files:
                    file_path = os.path.join(root, file_name)
                    # The blob name should be the relative path from the site_path
                    blob_name = os.path.relpath(file_path, site_path)
                    # Convert Windows paths to forward slashes for URLs
                    blob_name = blob_name.replace(os.sep, "/")

                    mime_type, _ = mimetypes.guess_type(file_path)
                    content_type = mime_type or "application/octet-stream"

                    storage.Blob(
                        f"{name}-blob-{blob_name}",
                        blob_name=blob_name,
                        account_name=storage_account.name,
                        container_name=static_website.container_name,
                        resource_group_name=resource_group.name,
                        source=pulumi.FileAsset(file_path),
                        content_type=content_type,
                        opts=pulumi.ResourceOptions(parent=self),
                    )

        # Capture the URL and make it available as a component property and output:
        self.url = storage_account.primary_endpoints.apply(lambda pe: pe.web)
        self.register_outputs({"url": self.url})
