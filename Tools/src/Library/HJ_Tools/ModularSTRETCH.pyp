<?xml version="1.0" encoding="UTF-8"?>
<Element xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" xsi:noNamespaceSchemaLocation="https://pythonparts.allplan.com/2027/schemas/PythonPart.xsd">
  <Script>
    <Name>HJ_Tools\ModularSTRETCH.py</Name>
    <Title>ModularSTRETCH</Title>
    <Uuid>4d341e3c-2da4-4f80-84e1-2020ca91c1bf</Uuid>
    <Version>1.01</Version>
    <Interactor>True</Interactor>
    <ReadLastInput>False</ReadLastInput>
  </Script>

  <Page>
    <Name>General</Name>
    <Text>Fläche bearbeiten</Text>
    <Parameters>
      <Parameter>
        <Name>VerticalProjection</Name>
        <Text>XY beibehalten (sonst Lot)</Text>
        <Value>True</Value>
        <ValueType>CheckBox</ValueType>
        <Visible>False</Visible>
      </Parameter>

      <Parameter>
        <Name>ContourGroup</Name>
        <Text>Kontur</Text>
        <ValueType>Expander</ValueType>
        <Parameters>
          <Parameter>
            <Name>CornerButtonRow</Name>
            <Text>Ecken</Text>
            <ValueType>Row</ValueType>
            <Parameters>
              <Parameter>
                <Name>InsertCorner</Name>
                <Text>Ecke einfügen</Text>
                <EventId>1001</EventId>
                <Value>15793</Value>
                <ValueType>PictureResourceButton</ValueType>
              </Parameter>

              <Parameter>
                <Name>RemoveCorner</Name>
                <Text>Ecke entfernen</Text>
                <EventId>1002</EventId>
                <Value>15795</Value>
                <ValueType>PictureResourceButton</ValueType>
              </Parameter>
            </Parameters>
          </Parameter>

          <Parameter>
            <Name>ContourDivider</Name>
            <Text/>
            <ValueType>Separator</ValueType>
          </Parameter>

          <Parameter>
            <Name>ReferenceLine</Name>
            <Text>Bis Bezugskante</Text>
            <EventId>1007</EventId>
            <Value>10003</Value>
            <ValueType>PictureResourceButton</ValueType>
          </Parameter>

          <Parameter>
            <Name>ToFace</Name>
            <Text>Schnitt mit Fläche</Text>
            <EventId>1009</EventId>
            <Value>12327</Value>
            <ValueType>PictureResourceButton</ValueType>
          </Parameter>
        </Parameters>
      </Parameter>

      <Parameter>
        <Name>SlopeGroup</Name>
        <Text>Neigung ändern</Text>
        <ValueType>Expander</ValueType>
        <Parameters>
          <Parameter>
            <Name>CrossSlopeRow</Name>
            <Text>Querneigung [%]</Text>
            <ValueType>Row</ValueType>
            <Value>OVERALL:1</Value>
            <Parameters>
              <Parameter>
                <Name>SlopeInfo</Name>
                <Text>Positive Werte = Steigung, negative Werte = Gefälle. Von der Fixkante aus nach innen gemessen.</Text>
                <Value>AllplanSettings.PictResPalette.eHotinfo</Value>
                <ValueType>Picture</ValueType>
              </Parameter>

              <Parameter>
                <Name>CrossSlope</Name>
                <Text/>
                <Value>2.0</Value>
                <ValueType>Double</ValueType>
                <MinValue>-10000</MinValue>
                <WidthInRow>100</WidthInRow>
              </Parameter>

              <Parameter>
                <Name>PickSlope</Name>
                <Text>Neigung übernehmen – Start- und Endpunkt wählen</Text>
                <EventId>1013</EventId>
                <Value>16095</Value>
                <ValueType>PictureResourceButton</ValueType>
                <WidthInRow>18</WidthInRow>
              </Parameter>
            </Parameters>
          </Parameter>

          <Parameter>
            <Name>TiltFace</Name>
            <Text>Neigen um feste Kante</Text>
            <EventId>1010</EventId>
            <ValueType>Button</ValueType>
          </Parameter>
        </Parameters>
      </Parameter>

      <Parameter>
        <Name>HeightGroup</Name>
        <Text>Absolute Höhe</Text>
        <ValueType>Expander</ValueType>
        <Parameters>
          <Parameter>
            <Name>TargetZRow</Name>
            <Text>Zielhöhe</Text>
            <ValueType>Row</ValueType>
            <Value>OVERALL:1</Value>
            <Parameters>
              <Parameter>
                <Name>HeightInfo</Name>
                <Text>Absolute Höhe eingeben und Eckpunkt wählen. Die Ecke bewegt sich auf kürzestem Weg in der Fläche zur Zielhöhe. Die Neigung bleibt gleich.</Text>
                <Value>AllplanSettings.PictResPalette.eHotinfo</Value>
                <ValueType>Picture</ValueType>
              </Parameter>

              <Parameter>
                <Name>TargetZ</Name>
                <Text/>
                <Value>0</Value>
                <ValueType>Length</ValueType>
                <WidthInRow>100</WidthInRow>
              </Parameter>

              <Parameter>
                <Name>PickZ</Name>
                <Text>Eckpunkt für Zielhöhe wählen</Text>
                <EventId>1014</EventId>
                <Value>18065</Value>
                <ValueType>PictureResourceButton</ValueType>
                <WidthInRow>18</WidthInRow>
              </Parameter>
            </Parameters>
          </Parameter>
        </Parameters>
      </Parameter>

      <Parameter>
        <Name>AreaGroup</Name>
        <Text>Flächeninformationen</Text>
        <ValueType>Expander</ValueType>
        <Parameters>
          <Parameter>
            <Name>SurfaceArea</Name>
            <Text>Fläche 3D [m²]</Text>
            <Value>–</Value>
            <ValueType>String</ValueType>
            <Enable>False</Enable>
          </Parameter>

          <Parameter>
            <Name>PlanArea</Name>
            <Text>Fläche im Grundriss [m²]</Text>
            <Value>–</Value>
            <ValueType>String</ValueType>
            <Enable>False</Enable>
          </Parameter>

          <Parameter>
            <Name>Perimeter</Name>
            <Text>Umfang 3D [m]</Text>
            <Value>–</Value>
            <ValueType>String</ValueType>
            <Enable>False</Enable>
          </Parameter>

          <Parameter>
            <Name>DeltaZ</Name>
            <Text>Höhenunterschied [m]</Text>
            <Value>–</Value>
            <ValueType>String</ValueType>
            <Enable>False</Enable>
          </Parameter>
        </Parameters>
      </Parameter>

      <Parameter>
        <Name>ColorGroup</Name>
        <Text>Konturfarben</Text>
        <ValueType>Expander</ValueType>
        <Parameters>
          <Parameter>
            <Name>OriginalColor</Name>
            <Text>Ausgangskontur</Text>
            <Value>4</Value>
            <ValueType>Color</ValueType>
          </Parameter>

          <Parameter>
            <Name>TrialColor</Name>
            <Text>Vorschau</Text>
            <Value>3</Value>
            <ValueType>Color</ValueType>
          </Parameter>
        </Parameters>
      </Parameter>

      <Parameter>
        <Name>HistoryDivider</Name>
        <Text/>
        <ValueType>Separator</ValueType>
      </Parameter>

      <Parameter>
        <Name>BackBeforeRow</Name>
        <Text>Rückgängig | Wiederherstellen</Text>
        <ValueType>Row</ValueType>
        <Parameters>
          <Parameter>
            <Name>UndoPreview</Name>
            <Text>Rückgängig</Text>
            <EventId>1005</EventId>
            <Value>16975</Value>
            <ValueType>PictureResourceButton</ValueType>
          </Parameter>

          <Parameter>
            <Name>RedoPreview</Name>
            <Text>Wiederherstellen</Text>
            <EventId>1006</EventId>
            <Value>16977</Value>
            <ValueType>PictureResourceButton</ValueType>
          </Parameter>
        </Parameters>
      </Parameter>

      <Parameter>
        <Name>ResetContour</Name>
        <Text>Zurücksetzen</Text>
        <EventId>1003</EventId>
        <Value>11169</Value>
        <ValueType>PictureResourceButton</ValueType>
      </Parameter>

      <Parameter>
        <Name>ApplyContour</Name>
        <Text>Übernehmen</Text>
        <EventId>1004</EventId>
        <Value>10427</Value>
        <ValueType>PictureResourceButton</ValueType>
      </Parameter>
    </Parameters>
  </Page>

  <Page>
    <Name>AnnotationPage</Name>
    <Text>Beschriftung</Text>
    <Parameters>
      <Parameter>
        <Name>PlaceSlope</Name>
        <Text>Neigung absetzen</Text>
        <EventId>1008</EventId>
        <Value>10427</Value>
        <ValueType>PictureResourceButton</ValueType>
      </Parameter>

      <Parameter>
        <Name>PlaceLevels</Name>
        <Text>Höhenkoten absetzen</Text>
        <EventId>1020</EventId>
        <Value>10291</Value>
        <ValueType>PictureResourceButton</ValueType>
      </Parameter>

      <Parameter>
        <Name>UnitsGroup</Name>
        <Text>Neigungsangaben</Text>
        <ValueType>Expander</ValueType>
        <Parameters>
          <Parameter>
            <Name>SlopeDigits</Name>
            <Text>Nachkommastellen</Text>
            <Value>2</Value>
            <ValueType>Integer</ValueType>
            <MinValue>0</MinValue>
            <MaxValue>6</MaxValue>
          </Parameter>

          <Parameter>
            <Name>ShowPercent</Name>
            <Text>Neigung [%]</Text>
            <Value>True</Value>
            <ValueType>CheckBox</ValueType>
          </Parameter>

          <Parameter>
            <Name>ShowDegrees</Name>
            <Text>Neigung [°]</Text>
            <Value>True</Value>
            <ValueType>CheckBox</ValueType>
          </Parameter>

          <Parameter>
            <Name>ShowPermille</Name>
            <Text>Neigung [‰]</Text>
            <Value>False</Value>
            <ValueType>CheckBox</ValueType>
          </Parameter>

          <Parameter>
            <Name>ShowOne</Name>
            <Text>Neigung 1:n</Text>
            <Value>False</Value>
            <ValueType>CheckBox</ValueType>
          </Parameter>

          <Parameter>
            <Name>ShowRatio</Name>
            <Text>Neigung x:y</Text>
            <Value>False</Value>
            <ValueType>CheckBox</ValueType>
          </Parameter>
        </Parameters>
      </Parameter>

      <Parameter>
        <Name>ArrowGroup</Name>
        <Text>Gefällepfeil</Text>
        <ValueType>Expander</ValueType>
        <Parameters>
          <Parameter>
            <Name>ArrowLength</Name>
            <Text>Linienlänge [mm]</Text>
            <Value>22</Value>
            <ValueType>Double</ValueType>
            <MinValue>0.1</MinValue>
          </Parameter>

          <Parameter>
            <Name>EndSymbolID</Name>
            <Text>Endsymbol (ID)</Text>
            <Value>108</Value>
            <ValueType>Integer</ValueType>
            <MinValue>1</MinValue>
          </Parameter>

          <Parameter>
            <Name>EndSymbolSize</Name>
            <Text>Symbolgröße [mm]</Text>
            <Value>4.8</Value>
            <ValueType>Double</ValueType>
            <MinValue>0.1</MinValue>
          </Parameter>

          <Parameter>
            <Name>ArrowFormatDivider</Name>
            <Text/>
            <ValueType>Separator</ValueType>
          </Parameter>

          <Parameter>
            <Name>ArrowFormat</Name>
            <Text/>
            <Value/>
            <ValueType>CommonProperties</ValueType>
          </Parameter>
        </Parameters>
      </Parameter>

      <Parameter>
        <Name>TextGroup</Name>
        <Text>Beschriftungstext</Text>
        <ValueType>Expander</ValueType>
        <Parameters>
          <Parameter>
            <Name>LabelFont</Name>
            <Text>Schriftart</Text>
            <Value>21</Value>
            <ValueType>Font</ValueType>
          </Parameter>

          <Parameter>
            <Name>LabelStyle</Name>
            <Text>Schriftschnitt</Text>
            <Value>0</Value>
            <ValueType>FontEmphasis</ValueType>
          </Parameter>

          <Parameter>
            <Name>LabelHeight</Name>
            <Text>Schrifthöhe [mm]</Text>
            <Value>2.5</Value>
            <ValueType>Double</ValueType>
            <MinValue>0.1</MinValue>
          </Parameter>

          <Parameter>
            <Name>FontWidth</Name>
            <Text>Schriftbreite [%]</Text>
            <Value>100</Value>
            <ValueType>Double</ValueType>
            <MinValue>1</MinValue>
          </Parameter>

          <Parameter>
            <Name>ArrowGapDivider</Name>
            <Text/>
            <ValueType>Separator</ValueType>
          </Parameter>

          <Parameter>
            <Name>ArrowGap</Name>
            <Text>Abstand zur Linie [mm]</Text>
            <Value>1.45</Value>
            <ValueType>Double</ValueType>
            <MinValue>0</MinValue>
          </Parameter>

          <Parameter>
            <Name>RowGap</Name>
            <Text>Zeilenabstand zusätzlich [mm]</Text>
            <Value>1.1</Value>
            <ValueType>Double</ValueType>
            <MinValue>0</MinValue>
          </Parameter>

          <Parameter>
            <Name>LabelFormatDivider</Name>
            <Text/>
            <ValueType>Separator</ValueType>
          </Parameter>

          <Parameter>
            <Name>LabelFormat</Name>
            <Text/>
            <Value/>
            <ValueType>CommonProperties</ValueType>
          </Parameter>
        </Parameters>
      </Parameter>

      <Parameter>
        <Name>EdgeGroup</Name>
        <Text>Höhenkoten und Kantenlängen</Text>
        <ValueType>Expander</ValueType>
        <Parameters>
          <Parameter>
            <Name>MeasureDigits</Name>
            <Text>Nachkommastellen Maße / Info</Text>
            <Value>3</Value>
            <ValueType>Integer</ValueType>
            <MinValue>0</MinValue>
            <MaxValue>6</MaxValue>
          </Parameter>

          <Parameter>
            <Name>ShowElevations</Name>
            <Text>Höhenkoten [m]</Text>
            <Value>True</Value>
            <ValueType>CheckBox</ValueType>
          </Parameter>

          <Parameter>
            <Name>ElevationLayer</Name>
            <Text>Layer Höhenkoten</Text>
            <Value>-1</Value>
            <ValueType>Layer</ValueType>
          </Parameter>

          <Parameter>
            <Name>ShowLengths</Name>
            <Text>Kantenlängen [m]</Text>
            <Value>False</Value>
            <ValueType>CheckBox</ValueType>
          </Parameter>

          <Parameter>
            <Name>MeasureDivider</Name>
            <Text/>
            <ValueType>Separator</ValueType>
          </Parameter>

          <Parameter>
            <Name>EdgeHeight</Name>
            <Text>Schrifthöhe [mm]</Text>
            <Value>2</Value>
            <ValueType>Double</ValueType>
            <MinValue>0.1</MinValue>
          </Parameter>

          <Parameter>
            <Name>EdgeGap</Name>
            <Text>Abstand zur Kante [mm]</Text>
            <Value>3</Value>
            <ValueType>Double</ValueType>
            <MinValue>0</MinValue>
          </Parameter>
        </Parameters>
      </Parameter>

      <Parameter>
        <Name>AnnoHistoryDivider</Name>
        <Text/>
        <ValueType>Separator</ValueType>
      </Parameter>

      <Parameter>
        <Name>AnnoBackBeforeRow</Name>
        <Text>Rückgängig | Wiederherstellen</Text>
        <ValueType>Row</ValueType>
        <Parameters>
          <Parameter>
            <Name>AnnoUndoPreview</Name>
            <Text>Rückgängig</Text>
            <EventId>1021</EventId>
            <Value>16975</Value>
            <ValueType>PictureResourceButton</ValueType>
          </Parameter>

          <Parameter>
            <Name>AnnoRedoPreview</Name>
            <Text>Wiederherstellen</Text>
            <EventId>1022</EventId>
            <Value>16977</Value>
            <ValueType>PictureResourceButton</ValueType>
          </Parameter>
        </Parameters>
      </Parameter>

      <Parameter>
        <Name>AnnoApplyContour</Name>
        <Text>Übernehmen</Text>
        <EventId>1023</EventId>
        <Value>10427</Value>
        <ValueType>PictureResourceButton</ValueType>
      </Parameter>
    </Parameters>
  </Page>

  <Page>
    <Name>BodyPage</Name>
    <Text>Extrusion</Text>
    <Parameters>
      <Parameter>
        <Name>Thickness</Name>
        <Text>Dicke</Text>
        <Value>200</Value>
        <ValueType>Length</ValueType>
      </Parameter>

      <Parameter>
        <Name>VerticalBody</Name>
        <Text>Dicke vertikal</Text>
        <Value>True</Value>
        <ValueType>CheckBox</ValueType>
      </Parameter>

      <Parameter>
        <Name>FlipBody</Name>
        <Text>Richtung umkehren</Text>
        <Value>False</Value>
        <ValueType>CheckBox</ValueType>
      </Parameter>

      <Parameter>
        <Name>BodyDivider</Name>
        <Text/>
        <ValueType>Separator</ValueType>
      </Parameter>

      <Parameter>
        <Name>CheckVolume</Name>
        <Text>Körper prüfen</Text>
        <EventId>1012</EventId>
        <ValueType>Button</ValueType>
      </Parameter>

      <Parameter>
        <Name>NewVolume</Name>
        <Text>Neuen Körper erzeugen</Text>
        <EventId>1011</EventId>
        <Value>10427</Value>
        <ValueType>PictureResourceButton</ValueType>
      </Parameter>

      <Parameter>
        <Name>BodyHistoryDivider</Name>
        <Text/>
        <ValueType>Separator</ValueType>
      </Parameter>

      <Parameter>
        <Name>BodyBackBeforeRow</Name>
        <Text>Rückgängig | Wiederherstellen</Text>
        <ValueType>Row</ValueType>
        <Parameters>
          <Parameter>
            <Name>BodyUndoPreview</Name>
            <Text>Rückgängig</Text>
            <EventId>1024</EventId>
            <Value>16975</Value>
            <ValueType>PictureResourceButton</ValueType>
          </Parameter>

          <Parameter>
            <Name>BodyRedoPreview</Name>
            <Text>Wiederherstellen</Text>
            <EventId>1025</EventId>
            <Value>16977</Value>
            <ValueType>PictureResourceButton</ValueType>
          </Parameter>
        </Parameters>
      </Parameter>

      <Parameter>
        <Name>BodyApplyContour</Name>
        <Text>Übernehmen</Text>
        <EventId>1026</EventId>
        <Value>10427</Value>
        <ValueType>PictureResourceButton</ValueType>
      </Parameter>
    </Parameters>
  </Page>
</Element>
