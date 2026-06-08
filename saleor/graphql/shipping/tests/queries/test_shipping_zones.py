from ....tests.utils import assert_no_permission, get_graphql_content

MULTIPLE_SHIPPING_QUERY = """
    query MultipleShippings($channel: String) {
        shippingZones(first: 100, channel: $channel) {
            edges {
                node {
                    id
                    name
                    priceRange {
                        start {
                            amount
                        }
                        stop {
                            amount
                        }
                    }
                    shippingMethods {
                        channelListings {
                            price {
                                amount
                            }
                        }
                    }
                    warehouses {
                        id
                        name
                    }
                }
            }
            totalCount
        }
    }
"""

SHIPPING_ZONE_SUMMARY_QUERY = """
    query ShippingZoneSummary($channel: String) {
        shippingZoneSummary(channel: $channel) {
            totalCount
            defaultCount
            methodCount
            channelCount
            countryCount
            channelSlug
        }
    }
"""


def test_shipping_zones_query(
    staff_api_client,
    shipping_zone,
    permission_manage_shipping,
    permission_manage_products,
    channel_USD,
):
    # given
    num_of_shippings = shipping_zone._meta.model.objects.count()
    variables = {"channel": channel_USD.slug}

    # when
    response = staff_api_client.post_graphql(
        MULTIPLE_SHIPPING_QUERY,
        variables,
        permissions=[permission_manage_shipping, permission_manage_products],
    )

    # then
    content = get_graphql_content(response)
    assert content["data"]["shippingZones"]["totalCount"] == num_of_shippings


def test_shipping_methods_query_with_channel(
    staff_api_client,
    shipping_zone,
    shipping_method_channel_PLN,
    permission_manage_shipping,
    permission_manage_products,
    channel_USD,
):
    # given
    shipping_zone.shipping_methods.add(shipping_method_channel_PLN)
    variables = {"channel": channel_USD.slug}

    # when
    response = staff_api_client.post_graphql(
        MULTIPLE_SHIPPING_QUERY,
        variables,
        permissions=[permission_manage_shipping, permission_manage_products],
    )

    # then
    content = get_graphql_content(response)
    assert (
        len(content["data"]["shippingZones"]["edges"][0]["node"]["shippingMethods"])
        == 1
    )


def test_shipping_methods_query(
    staff_api_client,
    shipping_zone,
    shipping_method_channel_PLN,
    permission_manage_shipping,
    permission_manage_products,
    channel_USD,
):
    # given
    shipping_zone.shipping_methods.add(shipping_method_channel_PLN)

    # when
    response = staff_api_client.post_graphql(
        MULTIPLE_SHIPPING_QUERY,
        permissions=[permission_manage_shipping, permission_manage_products],
    )

    # then
    content = get_graphql_content(response)
    assert (
        len(content["data"]["shippingZones"]["edges"][0]["node"]["shippingMethods"])
        == 2
    )


def test_shipping_zone_summary_requires_permission(staff_api_client):
    # given
    query = SHIPPING_ZONE_SUMMARY_QUERY

    # when
    response = staff_api_client.post_graphql(query)

    # then
    assert_no_permission(response)


def test_shipping_zone_summary(
    staff_api_client,
    shipping_zone,
    permission_manage_shipping,
    channel_USD,
):
    # given
    query = SHIPPING_ZONE_SUMMARY_QUERY
    shipping_zone.default = True
    shipping_zone.countries = ["US", "PL"]
    shipping_zone.save(update_fields=["default", "countries"])

    # when
    response = staff_api_client.post_graphql(
        query, permissions=[permission_manage_shipping]
    )

    # then
    content = get_graphql_content(response)
    data = content["data"]["shippingZoneSummary"]
    assert data["totalCount"] == 1
    assert data["defaultCount"] == 1
    assert data["methodCount"] == shipping_zone.shipping_methods.count()
    assert data["channelCount"] == shipping_zone.channels.count()
    assert data["countryCount"] == 2
    assert data["channelSlug"] is None


def test_shipping_zone_summary_with_channel(
    staff_api_client,
    shipping_zone,
    permission_manage_shipping,
    channel_USD,
):
    # given
    query = SHIPPING_ZONE_SUMMARY_QUERY
    variables = {"channel": channel_USD.slug}

    # when
    response = staff_api_client.post_graphql(
        query, variables, permissions=[permission_manage_shipping]
    )

    # then
    content = get_graphql_content(response)
    data = content["data"]["shippingZoneSummary"]
    assert data["totalCount"] == 1
    assert data["methodCount"] == shipping_zone.shipping_methods.count()
    assert data["channelSlug"] == channel_USD.slug
