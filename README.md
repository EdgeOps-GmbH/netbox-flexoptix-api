# NetBox flexoptix_api Plugin

This is an example implementation of the FLEXOPTIX API for usage in NetBox.

> [!CAUTION]
> This is just a proof of concept and not intended for production purposes and not actively maintained. Use at your own risk.
> This software is provided as is, without any warranties or support.

## Features

This plugin extends the Cable and Module Endpoints in NetBox by providing additional information retreived by querying the FLEXOPTIX API for the serial number reperesented in either:
  - the Serial Number of a Module
  - the Label of a Cable

For cables, the length and color attributes are automatically overwritten with the data pulled from the FLEXOPTIX API.

Fetched payloads are cached in the `FlexoptixSerial` model. Cache invalidation is explicit (per-serial refresh button or the `refresh_flexoptix` management command), since Flexoptix data is effectively immutable per serial.

## Compatibility

See [COMPATIBILITY.md](COMPATIBILITY.md).

## Screenshots

![Example Cable LookUp](docs/images/example_cable.png)

![Example Module LookUp](docs/images/example_module.png)


## Installing

For adding to a NetBox Docker setup see
[the general instructions for using netbox-docker with plugins](https://github.com/netbox-community/netbox-docker/wiki/Using-Netbox-Plugins).

While this is still in development and not yet on pypi you can install with pip:

```bash
pip install git+https://github.com/EdgeOps-GmbH/netbox-flexoptix-api
```


Enable the plugin in `/opt/netbox/netbox/netbox/configuration.py`,
 or if you use netbox-docker, your `/configuration/plugins.py` file :

```python
PLUGINS = ["flexoptix_api"]

PLUGINS_CONFIG = {
    "flexoptix_api": {
        "api_base": "https://www.flexoptix.net/rest/V1/",
        "api_user": "mail@example.com",
        "api_password": "FIXME-FIXME-FIXME-FIXME",
    }
}
```

`api_user` and `api_password` are declared as `required_settings` on the plugin config and must be present, or NetBox will refuse to start. Storing credentials in environment variables rather than verbatim in `configuration.py` is strongly recommended.

After enabling the plugin, run the migrations to create the cache table and register the `flexoptix_serial` custom field, then restart NetBox:

```bash
cd /opt/netbox/netbox
python manage.py migrate
python manage.py collectstatic --no-input
sudo systemctl restart netbox netbox-rq
```

## Configuration

This plugin only requires the API-credentials set as part of `PLUGINS_CONFIG` as mentioned above.

| Key            | Required | Default                                | Description                    |
| -------------- | -------- | -------------------------------------- | ------------------------------ |
| `api_base`     | no       | `https://www.flexoptix.net/rest/V1/`   | Flexoptix REST API base URL    |
| `api_user`     | yes      | —                                      | Flexoptix API username (email) |
| `api_password` | yes      | —                                      | Flexoptix API password         |

## Usage

For detailed usage instructions, please refer to the [documentation](https://momorientes.github.io/flexoptix-api/).

Set the `flexoptix_serial` custom field on a Cable or Module to the relevant serial number. The plugin will render Flexoptix metadata in a side panel on the object detail page, and on cable save populate `length` and `color` from the Flexoptix payload.

To refresh the cached payload for a serial, either click "Refresh from Flexoptix" on the FlexoptixSerial detail page, or run:

```bash
python manage.py refresh_flexoptix --serial <SERIAL>
python manage.py refresh_flexoptix --all
```

## Development

```bash
git clone https://github.com/EdgeOps-GmbH/netbox-flexoptix-api
cd netbox-flexoptix-api
pip install -e ".[test]"
pre-commit install
pytest
```


### Acknowledgements

This plugin was developed by EdgeOps GmbH in collaboration with FLEXOPTIX GmbH, who were kind enough to take the time and effort to implement our feature request into their product.

If you are interested in a production ready version of this plugin or other custom NetBox plugins, feel free to reach out to [hello@edgeops.de](mailto:hello@edgeops.de) at any time.
