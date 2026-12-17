<?xml version="1.0" encoding="UTF-8"?>
<Element xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="https://pythonparts.allplan.com/2027/schemas/PythonPart.xsd">
    <Script>
        <Name>tools_dev\TerrainGEN.py</Name>
        <Title>TerrainGEN</Title>
        <Version>1.0</Version>
        <Uuid>7aa8559d-bf5c-4195-895b-ecc2ae82aafe</Uuid>
        <Interactor>False</Interactor>
    </Script>
    <Page>
        <Name>FirstPage</Name>
        <Text>Erste Seite</Text>
        <Parameters>
            <Parameter>
                <Name>SelectionButtonRow</Name>
                <Value>OVERALL</Value>
                <Text></Text>
                <ValueType>Row</ValueType>
                <Parameters>
                    <Parameter>
                        <Name>TerrainPoints</Name>
                        <Text>Geländepunkte</Text>
                        <EventId>1000</EventId>
                        <ValueType>Button</ValueType>
                        <HeightInRow>50</HeightInRow>
                    </Parameter>

                    <Parameter>
                        <Name>BreakLine</Name>
                        <Text>Bruchkanten</Text>
                        <EventId>1001</EventId>
                        <ValueType>Button</ValueType>
                        <HeightInRow>50</HeightInRow>
                    </Parameter>

                    <Parameter>
                        <Name>Border</Name>
                        <Text>Umgrenzung</Text>
                        <EventId>1002</EventId>
                        <ValueType>Button</ValueType>
                        <HeightInRow>50</HeightInRow>
                    </Parameter>
                </Parameters>
            </Parameter>
            <Parameter>
                <Name>InfoExpander</Name>
                <Text>Info</Text>
                <Value>False</Value>
                <ValueType>Expander</ValueType>
                <Parameters>
                    <Parameter>
                        <Name>PointCount</Name>
                        <Text>Punktanzahl:</Text>
                        <Value>-</Value>
                        <ValueType>Text</ValueType>
                    </Parameter>
                </Parameters>
            </Parameter>

        </Parameters>
    </Page>
</Element>