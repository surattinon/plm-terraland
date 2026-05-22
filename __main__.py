import pulumi

# Custom components
from components import staticweb

website = staticweb.AzureStaticWebsite('pflio-web', files=["index.html"])

pulumi.export('url', website.url)