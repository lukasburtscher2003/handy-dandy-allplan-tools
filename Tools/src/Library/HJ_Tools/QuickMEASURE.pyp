<?xml version='1.0' encoding='UTF-8'?>
<Element xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="https://pythonparts.allplan.com/2027/schemas/PythonPart.xsd">
    <Script>
        <Name>HJ_Tools\QuickMEASURE.py</Name>
        <Title>QuickMEASURE</Title>
        <Version>1.0</Version>
        <Uuid>64008dcc-adf6-5c5d-9fe2-7502e64826d5</Uuid>
        <Interactor>False</Interactor>
    </Script>

    <Page>
        <Name>General</Name>
        <Text>QuickMEASURE</Text>

        <!-- Interner Auswahlmodus -->
        <Parameters>
            <Parameter>
                <Name>MultiMode</Name>
                <Value>False</Value>
                <ValueType>CheckBox</ValueType>
                <Visible>False</Visible>
            </Parameter>

            <!-- Steuerung -->

            <Parameter>
                <Name>SelectionRow</Name>
                <Text>Auswahlmodus</Text>
                <Value>OVERALL</Value>
                <ValueType>Row</ValueType>

                <Parameters>
                    <Parameter>
                        <Name>SwitchMode</Name>
                        <Text>Einzelauswahl</Text>
                        <TextDyn>"Mehrfachauswahl" if MultiMode else "Einzelauswahl"</TextDyn>
                        <EventId>1000</EventId>
                        <WidthInRow>70</WidthInRow>
                        <HeightInRow>32</HeightInRow>
                        <ValueType>Button</ValueType>
                    </Parameter>

                    <Parameter>
                        <Name>Reset</Name>
                        <Text>Reset</Text>
                        <EventId>1001</EventId>
                        <WidthInRow>70</WidthInRow>
                        <HeightInRow>32</HeightInRow>
                        <ValueType>Button</ValueType>
                    </Parameter>
                </Parameters>
            </Parameter>

            <!-- Ergebnisse -->
            <Parameter>
                <Name>Quantities</Name>
                <Text>Mengen</Text>
                <Value>False</Value>
                <ValueType>Expander</ValueType>
                <Parameters>
                    <Parameter>
                        <Name>ElementCount</Name>
                        <Text>Ausgewählte Elemente</Text>
                        <Value>0</Value>
                        <ValueType>Text</ValueType>
                        <FontFaceCode>1</FontFaceCode>
                        <FontStyle>3</FontStyle>
                        <Orientation>Right</Orientation>
                    </Parameter>

                    <Parameter>
                        <Name>ElementName</Name>
                        <Text>Bezeichnung</Text>
                        <Value>-</Value>
                        <ValueType>Text</ValueType>
                        <FontFaceCode>1</FontFaceCode>
                        <FontStyle>3</FontStyle>
                        <Orientation>Right</Orientation>
                    </Parameter>

                    <Parameter>
                        <Name>Material</Name>
                        <Text>Material</Text>
                        <ValueType>Text</ValueType>
                        <FontFaceCode>1</FontFaceCode>
                        <FontStyle>3</FontStyle>
                        <Orientation>Right</Orientation>
                    </Parameter>

                    <Parameter>
                        <Name>Trade</Name>
                        <Text>Gewerk</Text>
                        <Value>-</Value>
                        <ValueType>Text</ValueType>
                        <FontFaceCode>1</FontFaceCode>
                        <FontStyle>3</FontStyle>
                        <Orientation>Right</Orientation>
                    </Parameter>

                    <Parameter>
                        <Name>Length</Name>
                        <Text>Länge [m]</Text>
                        <Value>-</Value>
                        <ValueType>Text</ValueType>
                        <FontFaceCode>1</FontFaceCode>
                        <FontStyle>3</FontStyle>
                        <Orientation>Right</Orientation>
                    </Parameter>

                    <Parameter>
                        <Name>Area</Name>
                        <Text>Fläche [m²]</Text>
                        <Value>-</Value>
                        <ValueType>Text</ValueType>
                        <FontFaceCode>1</FontFaceCode>
                        <FontStyle>3</FontStyle>
                        <Orientation>Right</Orientation>
                    </Parameter>

                    <Parameter>
                        <Name>Volume</Name>
                        <Text>Nettovolumen [m³]</Text>
                        <Value>-</Value>
                        <ValueType>Text</ValueType>
                        <FontFaceCode>1</FontFaceCode>
                        <FontStyle>3</FontStyle>
                        <Orientation>Right</Orientation>
                    </Parameter>
                </Parameters>
            </Parameter>
        </Parameters>
    </Page>
</Element>