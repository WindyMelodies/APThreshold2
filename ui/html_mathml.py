import os

html_mathml_1 = """<html>
            <head><meta charset="UTF-8">
            <style>
            .math-container {
            line-height: 1; 
            }
            math {
              font-family: "Microsoft YaHei UI", "Microsoft YaHei", sans-serif;
              font-size: 14px; 
            }
            p {
              font-family: "Microsoft YaHei UI", "Microsoft YaHei", sans-serif;
              font-size: 14px; 
            }
            </style>
            </head>
            <body>


            <p>Threshold equation:<p>


            <math display="block">

            <msub>
            <mi>&tau;</mi>
            <mi>&theta;</mi>
            </msub>

            <mfrac>
            <mstyle mathsize="14px">
            <mrow><mn>d</mn><mi>&theta;</mi></mrow>
            </mstyle>
            <mstyle mathsize="14px">
            <mrow>
            <mn>d</mn>
            <mi>t</mi>
            </mrow>
            </mstyle>
            </mfrac>

            <mn>=</mn>

            <msub>
            <mi>&theta;</mi>
            <mn>&infin;</mn>
            </msub>

            <mn>(</mn>

            <msub>
            <mi>V</mi>
            <mn>m</mn>
            </msub>

            <mn>)</mn>
            <mn>&minus;</mn>
            <mi>&theta;</mi>

            </math>
            <math display="block">

            <msub>
            <mi>&theta;</mi>
            <mn>&infin;</mn>
            </msub>

            <mn>(</mn>

            <msub>
            <mi>V</mi>
            <mn>m</mn>
            </msub>

            <mn>)=</mn>
            <mi>&alpha;</mi><mn>(</mn>
            <msub>
            <mi>V</mi>
            <mn>m</mn>
            </msub>
            <mn>
            &minus;
            </mn>
            <msub>
            <mi>V</mi>
            <mn>i</mn>
            </msub>
            <mn>)</mn>
            <mn>&plus;</mn>
            <msub>
            <mi>V</mi>
            <mn>T</mn>
            </msub>
            <mn>&plus;</mn>
            <msub>
            <mi>k</mi>
            <mn>a</mn>
            </msub>
            <mtext>log(</mtext>
            <mn>1&plus;exp(</mn>
            <mfrac>
            <mstyle mathsize="14px">
            <mrow>
            <msub>
            <mi>V</mi>
            <mn>i</mn>
            </msub>
            <mn>&minus;</mn>
            <msub>
            <mi>V</mi>
            <mn>m</mn>
            </msub>
            </mrow>
            </mstyle>
            <mstyle mathsize="14px">
            <mrow>
            <msub>
            <mi>k</mi>
            <mn>i</mn>
            </msub>
            </mrow>
            </mstyle>
            </mfrac>
            <mn>))</mn>



            </body>
            </html>"""
"""<mn>(</mn>
                        <msub>
                        <mi>V</mi>
                        <mn>m</mn>
                        </msub>
                        <mn>)</mn>"""
html_mathml_2 = """<html>
                        <head><meta charset="UTF-8">
                        <style>
                        .math-container {
                        line-height: 1; 
                        }
                        math {
                          font-family: "Microsoft YaHei UI", "Microsoft YaHei", sans-serif;
                          font-size: 14px;
                        }
                        p {
                          font-family: "Microsoft YaHei UI", "Microsoft YaHei", sans-serif;
                          font-size: 14px;
                        }
                        </style>
                        </head>
                        <body>


                        <p>Threshold equation:<p>


                        <math display="block">

                        <msub>
                        <mi>&tau;</mi>
                        <mi>&theta;</mi>
                        </msub>
                        
                        <mfrac>
                        <mstyle mathsize="14px">
                        <mrow><mn>d</mn><mi>&theta;</mi></mrow>
                        </mstyle>
                        <mstyle mathsize="14px">
                        <mrow>
                        <mn>d</mn>
                        <mi>t</mi>
                        </mrow>
                        </mstyle>
                        </mfrac>

                        <mn>=</mn>

                        <msub>
                        <mi>&theta;</mi>
                        <mn>&infin;</mn>
                        </msub>

                        <mn>(</mn>

                        <msub>
                        <mi>V</mi>
                        <mn>m</mn>
                        </msub>

                        <mn>)</mn>
                        <mn>&minus;</mn>
                        <mi>&theta;</mi>
                        </math>

                        <math display="block">

                        <msub>
                        <mi>&theta;</mi>
                        <mn>&infin;</mn>
                        </msub>

                        <mn>(</mn>

                        <msub>
                        <mi>V</mi>
                        <mn>m</mn>
                        </msub>

                        <mn>)=</mn>
                        <msub>
                        <mi>V</mi>
                        <mn>T</mn>
                        </msub>
                        <mn>&plus;</mn>
                        <msub>
                        <mi>k</mi>
                        <mn>a</mn>
                        </msub>
                        <mtext>log(</mtext>
                        <mn>1&plus;exp(</mn>
                        <mfrac>
                        <mstyle mathsize="14px">
                        <mrow>
                        <msub>
                        <mi>V</mi>
                        <mn>i</mn>
                        </msub>
                        <mn>&minus;</mn>
                        <msub>
                        <mi>V</mi>
                        <mn>m</mn>
                        </msub>
                        </mrow>
                        </mstyle>
                        <mstyle mathsize="14px">
                        <mrow>
                        <msub>
                        <mi>k</mi>
                        <mn>i</mn>
                        </msub>
                        </mrow>
                        </mstyle>
                        </mfrac>
                        <mn>))</mn>
                        </math>


                        </body>
                        </html>"""
"""<mn>(</mn>
            <msub>
            <mi>V</mi>
            <mn>m</mn>
            </msub>
            <mn>)</mn>"""
html_mathml_3 = """<html>
            <head><meta charset="UTF-8">
            <style>
            .math-container {
            line-height: 1;
            }
            math {
              font-family: "Microsoft YaHei UI", "Microsoft YaHei", sans-serif;
              font-size: 14px;
            }
            p {
              font-family: "Microsoft YaHei UI", "Microsoft YaHei", sans-serif;
              font-size: 14px; 
            }
            </style>
            </head>
            <body>

            <p>Threshold equation:<p>


            <math display="block">

            <msub>
            <mi>&tau;</mi>
            <mi>&theta;</mi>
            </msub>
            
            
            
            <mfrac>
            <mstyle mathsize="14px">
            <mrow><mn>d</mn><mi>&theta;</mi></mrow>
            </mstyle>
            <mstyle mathsize="14px">
            <mrow>
            <mn>d</mn>
            <mi>t</mi>
            </mrow>
            </mstyle>
            </mfrac>

            <mn>=</mn>

            <msub>
            <mi>&theta;</mi>
            <mn>&infin;</mn>
            </msub>

            <mn>(</mn>

            <msub>
            <mi>V</mi>
            <mn>m</mn>
            </msub>

            <mn>)</mn>
            <mn>&minus;</mn>
            <mi>&theta;</mi>
            </math>

            <math display="block">

            <msub>
            <mi>&theta;</mi>
            <mn>&infin;</mn>
            </msub>

            <mn>(</mn>

            <msub>
            <mi>V</mi>
            <mn>m</mn>
            </msub>

            <mn>)=</mn>
            <msub>
            <mi>V</mi>
            <mn>T</mn>
            </msub>
            <mn>,</mn>
            <mspace width="0.5em"/>
            <mn>if</mn>
            <mspace width="0.5em"/>
            <msub>
              <mi>V</mi>
              <mn>m</mn>
            </msub>
            <mo>&lt;</mo>
            <msub>
              <mi>V</mi>
              <mn>i</mn>
            </msub>

            </math>

            <math display="block">

            <msub>
            <mi>&theta;</mi>
            <mn>&infin;</mn>
            </msub>

            <mn>(</mn>

            <msub>
            <mi>V</mi>
            <mn>m</mn>
            </msub>

            <mn>)=</mn>

            <mfrac>
            <mstyle mathsize="14px">
            <mrow>
            <msub>
            <mi>k</mi>
            <mn>a</mn>
            </msub>
            </mrow>
            </mstyle>
            <mstyle mathsize="14px">
            <mrow>
            <msub>
            <mi>k</mi>
            <mn>i</mn>
            </msub>
            </mrow>
            </mstyle>
            </mfrac>
            <mn>(</mn>
            <msub>
            <mi>V</mi>
            <mn>m</mn>
            </msub>
            <mn>&minus;</mn>
            <msub>
            <mi>V</mi>
            <mn>i</mn>
            </msub>
            <mn>)</mn>
            <mo>&plus;</mo>
            <msub>            
            <mi>V</mi>
            <mn>T</mn>
            </msub>
            <mn>,</mn>
            <mspace width="0.5em"/>
            <mn>if</mn>
            <mspace width="0.5em"/>
            <msub>
              <mi>V</mi>
              <mn>m</mn>
            </msub>
            <mo>&gt;</mo>
            <msub>
              <mi>V</mi>
              <mn>i</mn>
            </msub>

            </math>
            </body>
            </html>"""


def load_html_content(filename):
    """Read and return the HTML file content from the ui folder."""
    file_path = os.path.join(os.getcwd(),'ui',filename)
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return f"<html><body><h3>Error: File {filename} not found!</h3></body></html>"