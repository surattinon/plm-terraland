import pulumi
from pulumi_azure_native import storage, resources
from typing import Optional, Sequence

# A component that encapsulates creating an Azure hosted static website.
class AzureStaticWebsite(pulumi.ComponentResource):
    def __init__(self,
                 name: str,
                 files: Optional[Sequence[str]] = None,
                 opts = None):
        super().__init__('quickstart:index:AzureStaticWebsite', name, { 'files': files }, opts)

        # Create a resource group
        resource_group = resources.ResourceGroup('plm-rg-pflio-web-',
            # Set the parent to the component (step #2) above.
            # Also, do the same for all other resources below.
            opts=pulumi.ResourceOptions(parent=self),
        )

        # Create a storage account
        storage_account = storage.StorageAccount('plmstrgaccpflio',
            resource_group_name=resource_group.name,
            kind=storage.Kind.STORAGE_V2,
            sku={
                'name': storage.SkuName.STANDARD_LRS,
            },
            opts=pulumi.ResourceOptions(parent=self),
        )

        # Enable static website support
        static_website = storage.StorageAccountStaticWebsite('static-website',
            account_name=storage_account.name,
            resource_group_name=resource_group.name,
            index_document='index.html',
            opts=pulumi.ResourceOptions(parent=self),
        )

        # Ensure files are not None before loop
        if files is not None:
            # Upload each file as a blob:
            for file in files:
                storage.Blob(
                    file,
                    account_name=storage_account.name,
                    container_name=static_website.container_name,
                    resource_group_name=resource_group.name,
                    source=pulumi.FileAsset(file),
                    content_type='text/html',
                    opts=pulumi.ResourceOptions(parent=self),
                )

        # Capture the URL and make it available as a component property and output:
        self.url = storage_account.primary_endpoints.apply(lambda pe: pe.web)
        self.register_outputs({ 'url': self.url }) # Signal component completion.