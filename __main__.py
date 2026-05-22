import pulumi

# Custom components
from components import staticweb

website = staticweb.AzureStaticWebsite("pflio-web", site_path="www")

pulumi.export("url", website.url)
