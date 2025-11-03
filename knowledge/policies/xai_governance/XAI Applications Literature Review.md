# XAI Applications Literature Review

**Source PDF**: XAI Applications Literature Review.pdf

**Total Pages**: 30

---

## Page 1

Received 13 February 2025, accepted 24 February 2025, date of publication 28 February 2025, date of current version 11 March 2025.
Digital Object Identifier 10.1 109/ACCESS.2025.3546681
A Literature Review on Applications of
Explainable Artificial Intelligence (XAI)
KHUSHI KALASAMPATH
1, K. N. SPOORTHI
1, SREEPARVATHY SAJEEV
1,
SAHIL SARMA KUPPA
1, KAVYA AJAY
1, AND ANGULAKSHMI MARUTHAMUTHU
2
1School of Computer Science and Engineering, Vellore Institute of Technology, Vellore 632014, India
2School of Computer Science Engineering and Information Systems, Vellore Institute of Technology, Vellore 632014, India
Corresponding author: Angulakshmi Maruthamuthu (angulakshmi.m@vit.ac.in)
This work was supported by Vellore Institute of Technology, Vellore, India.
ABSTRACT As AI technologies, particularly deep learning models, have advanced, their inherent ‘‘black
box’’ nature has raised significant concerns regarding accountability, fairness, and trust, especially in critical
domains such as healthcare, finance, and criminal justice. We present a detailed exploration of XAI,
emphasizing its essential role in improving the interpretability and transparency of complex AI systems in
various application domains. Health-related applications were notably using XAI, emphasizing diagnostics,
and medical imaging. Other notable domains of use of XAI is encompassed environmental and agricultural
management, industrial optimization, cybersecurity, finance, transportation, and social media. Furthermore,
nascent applications in law, education, and social care underscore the growing influence of XAI. The
analysis indicates a prevalent application of local explanation techniques, especially SHAP and LIME, with
a preference for SHAP due to its stability and mathematical assurances. Each technique is analysed for
its strengths and limitations in providing clear, actionable insights into model decision-making processes,
thereby aiding stakeholders in understanding AI behaviour. Ultimately, this document underscores the
critical challenges for XAI in fostering user trust, enhancing decision-making processes, and ensuring that
AI technologies are utilized responsibly and ethically across various applications, paving the way for a more
transparent and accountable AI landscape. We believe that by serving as a guide for future studies in the
area, our systematic review contributes to the body of literature on XAI.
INDEX TERMS XAI, deep learning, machine learning, applications, challenges.
I. INTRODUCTION
We define the term AI as a system’s capability to correctly
interpret, to learn from external data provided, and to use
that knowledge to meet particular goals by adjusting as nec-
essary [1]. AI solutions are being utilized more and more
for intricate computational assignments, providing top-notch
performance in the current rapid technological environment.
Their use extends across healthcare, finance, transporta-
tion, and education, all of which have a significant impact
on society. With the progress of AI, operational efficiency
improves but also comes with ethical challenges. Its incorpo-
ration into everyday activities is expected to change how we
work, reside, and communicate, stressing the importance of
The associate editor coordinating the review of this manuscript and
approving it for publication was Wojciech Sałabun
 .carefully embracing its possibilities and ramifications. [2],
[3],[4],[5],[6],[7],[8].
AI is smoothly incorporated into our everyday routines
with tools like Google Home and Siri, as well as functions
such as predictive text on phone keyboards and advanced
computer vision in self-driving cars. These advancements
improve user experience and productivity by modernizing
old processes. For example, hands-free access to information
is made easier by voice-activated assistants, and communi-
cation is simplified by predictive text. Computer vision is
transforming transportation by allowing for safer navigation.
AI’s significant role in recent technological advancements
is exemplified by its widespread adoption. Through the
examination of extensive data collections and the identifi-
cation of patterns, AI enhances creativity and enhances
productivity in various sectors such as healthcare, finance,
VOLUME 13, 2025
2025 The Authors. This work is licensed under a Creative Commons Attribution 4.0 License.
For more information, see https://creativecommons.org/licenses/by/4.0/ 41111

## Page 2

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
FIGURE 1. AI vs. ML vs. DL vs. XAI. Adapted from [116].
entertainment, and education. This development highlights
the crucial importance of AI in shaping a future where tech-
nology and human capability come together. Nevertheless,
the difficulty of AI models creates difficulties because their
decision-making processes may become unclear, leading to
worries about trust and accountability. It is crucial to compre-
hend how AI arrives at decisions for responsible utilization
and trust from the public. The increasing focus on XAI aims
to enhance clarity in AI decision-making and promote trust
by improving Transparency.
Fig. 1 illustrates how XAI, Machine Learning, Deep Learn-
ing, and Artificial Intelligence are related [116]. As AI
technology progresses, there is a growing urgency for clar-
ity and comprehensibility. Maintaining a balance between
performance and explainability is crucial for both individu-
als and society. Continuing research in XAI is focused on
explaining AI capabilities, encouraging ethical and respon-
sible use of technology, and empowering a knowledgeable
society to interact with advancing AI systems [9],[10], [11].
The existing neural network models are often seen as opaque
models because of their complex structures and the com-
plicated nature of their internal processes. As these models
become more complicated, they offer impressive abilities,
achieving extremely accurate predictions for various com-
puting tasks. This significant progress has resulted in their
extensive use for making important forecasts in diverse cru-
cial areas like healthcare diagnoses, financial predictions,
and self-driving vehicles. Nevertheless, even though the effi-
ciency of these black-box models is indisputable, the opacity
in their decision-making procedures brings up crucial con-
cerns regarding trust and responsibility. Consequently, there
is a growing need for ongoing research to uncover methods
that can clarify how these models work and give stakeholders
a better understanding of their decision-making process [12].
The issue worsens when AI systems make decisions that
cannot be justified, rationalized, or explained. The absence
of transparency may result in users and stakeholders feeling
hesitant due to uncertainty regarding important decisions.When people face decisions that appear random or unclear,
it brings up important issues regarding responsibility and
moral consequences. Ensuring AI systems generate decisions
that are transparent and defensible is crucial for building trust
and promoting responsible usage [13].
Lately, improvements in advanced AI systems have made
human involvement less necessary in numerous situations.
With these systems handling increasingly complicated tasks,
it is becoming more crucial to comprehend and analyze the
decisions or predictions they produce. Ensuring clarity is
crucial for building trust with users and ensuring the respon-
sible and ethical operation of AI technologies. Stakeholders
can improve their ability to evaluate the reliability of these
systems and make informed decisions about their critical
application by understanding how they reach their conclu-
sions [14]. For example, providing clarifications or analyses
on the results of an AI system is essential in the field of preci-
sion medicine. In this industry, AI-driven real-time decisions
can greatly affect patient results, highlighting the importance
of comprehending the reasoning behind suggestions. Like-
wise, in self-driving cars, the capacity to understand choices
regarding driving and security can result in life-threatening
outcomes. In network security, it is crucial to comprehend the
behaviour of legitimate traffic to protect systems from poten-
tial threats, just as it is important for financial companies to
be transparent in their decisions to maintain consumer trust
and regulatory compliance.
The emergence and increasing popularity of XAI tackle the
issues of explainability, understandability, and interpretabil-
ity linked to intricate black-box AI systems [15]. XAI is
transforming different machine learning methods through
the creation of models that not only uphold high predictive
accuracy but also offer more transparent explanations of their
results. This clear system design enables end-users to under-
stand and have confidence in the decisions of AI systems,
leading to improved performance in important scenarios. Fur-
thermore, XAI allows system developers to pinpoint flaws
in their models, aiding in the ongoing enhancement of pre-
dictive precision. Post-hoc explanations are important tools
that provide justification for particular decisions made by
AI, offering more detailed insights into each result. More-
over, visualizations have the potential to improve users’
comprehension, facilitating more effective interpretation and
interaction with AI systems. XAI is essential for responsible
and effective use of AI in different areas by making complex
algorithms understandable to humans. Fig. 2shows the pro-
cess of XAI.
In this paper, we will conduct a thorough literature review
on XAI, focusing on its evolution, significance, and appli-
cation across various domains. We will survey a range
of XAI techniques, including SHAP, LIME, and visualiza-
tion methods like CAM and Grad-CAM, evaluating their
effectiveness in enhancing model interpretability and trans-
parency. Additionally, we will analyze existing studies that
highlight the ethical implications of XAI, the development
of context-specific evaluation metrics, and the role of XAI
41112 VOLUME 13, 2025

## Page 3

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
FIGURE 2. Process of Explainable AI. Adapted from [117].
in promoting accountability and trust in critical sectors such
as healthcare, finance, and criminal justice. By synthesizing
findings from diverse research efforts, this review aims to
provide a comprehensive understanding of the current state of
XAI and its potential to influence responsible AI deployment
and user decision-making processes.
Figure. 4 illustrates the annual number of articles pub-
lished on topics related to XAI from 2014 to 2024. The data
was obtained using queries that include keywords such as
‘Explainable AI,’ ’XAI,’ and related terms through Google
Scholar’s advanced search [111], [120].
The remaining sections of the paper are organized as
depicted in Figure 3. In Section II, the historical context
and evolution of XAI is discussed. Section IIIillustrates
key concepts of Explainability; Section IVelaborates on the
types of explanations; Section Vfocuses on techniques for
XAI; Section VIdescribes the literature review; Section VII
explains the challenges of XAI, and Section VIII finally
concludes the paper.
A. METHODOLOGY
The Preferred Reporting Items for Systematic Reviews and
Meta-Analyses (PRISMA) framework plays a critical role
in drafting review papers. It supports systematic reviews
by promoting transparency in meta-analyses, ensuring clear
reporting of objectives, and drawing reliable and relevant
conclusions from study findings. Consequently, this review
adopts the PRISMA approach for conducting a comprehen-
sive literature review on XAI as depicted in Figure 5.
1) INITIAL SEARCHING
The research materials utilized in this study were sourced
from esteemed scientific journals spanning the period from
August 2016 to December 2024, with searches conducted
via the Google Scholar platform. A thorough compilation
of scholarly articles was carefully chosen from renowned
academic databases, including IEEE Xplore, Springer Link,
ScienceDirect, arXiv, ACM Digital Library, ResearchGate,
MDPI, and more. An initial selection of 121 papers was
made based on their relevance to the subject matter andspecified keywords. Table. 1provides a detailed overview of
the methodology employed to identify materials from these
diverse electronic sources.
2) SEARCHING QUERY AND KEYWORDS
To conduct a thorough literature search for our XAI-based
review, we utilized specific combinations of search queries
and keywords, as presented in Table 2. The domains of
interest include environment, education, social media, cyber-
security, finance, law, agriculture, and healthcare, reflecting
the diverse applications of XAI. Key search terms were ‘‘XAI
AND environment OR climate change OR sustainability,’’
‘‘XAI AND education OR learning systems OR adaptive
learning,’’ ‘‘XAI AND social media OR user behaviour OR
misinformation,’’ ‘‘XAI AND cybersecurity OR data pro-
tection OR threat detection,’’ ‘‘XAI AND finance OR risk
analysis OR credit scoring,’’ ‘‘XAI AND law OR legal
compliance OR judicial systems,’’ ‘‘XAI AND agriculture
OR crop prediction OR resource optimization,’’ and ‘‘XAI
AND healthcare OR medical imaging OR clinical decision-
making.’’
3) INCLUSION AND EXCLUSION CRITERIA SET
To obtain the final research papers, the PRISMA protocols
and principles were followed to establish a standardized set
of Inclusion Criteria (IC) and Exclusion Criteria (EC). The
inclusion criteria specify the standards that papers must meet
to be considered, while the exclusion criteria identify articles
that fall outside the scope of inclusion. This manual screening
process enhances the transparency of the selection process.
Table. 3outlines the inclusion and exclusion criteria defined
for this study.
II. HISTORICAL CONTEXT AND EVOLUTION OF XAI
The importance of XAI has increased as artificial intelli-
gence systems have become more complex and widespread.
Throughout history, the necessity for interpretability can be
linked to the beginnings of AI when systems were mainly
rule-based and easier to comprehend.
VOLUME 13, 2025 41113

## Page 4

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
FIGURE 3. Section organization of the review.
For example, in the 1970s and 1980s, expert systems
such as MYCIN were created to offer users decision rules
that were transparent and reliable, especially in the field
of medical diagnosis. Nevertheless, with the adoption of
advanced statistical techniques and machine learning, espe-
cially with the emergence of deep learning in the 2010s,
the visibility of these models decreased, resulting in a
‘‘black box’’ effect [16]. Recent studies emphasize the
importance of explainability, especially in critical areas like
healthcare, finance, and criminal justice. A detailed analysis
in 2020 highlights the importance of comprehending the
decision-making processes of AI systems as they are used
more in important fields, for accountability and ethical rea-
sons [17]. This need for openness mirrors the public’s desire
for confidence in AI systems, particularly as they impact
important choices in life [18]. Recently, several methodshave been developed to tackle the interpretability of intricate
models. Significantly, techniques that do not rely on specific
models, such as LIME and SHAP, have become popular.
These techniques reveal how different features impact model
predictions by determining the contribution of each feature to
a specific result. New research conducted in late 2020 shows
how these methods can clarify intricate models, leading to
increased trust from users [19].
Furthermore, the moral consequences of AI have become
central in debates about explainability. It was found that
a lack of transparency in AI systems can result in biased
outcomes, emphasizing the importance of explainability
for both user trust and ensuring fairness and accountabil-
ity[20], [112]. As AI technologies are more incorporated
into societal structures, regulatory bodies are giving impor-
tance to explainability in their guidelines. For instance, the
41114 VOLUME 13, 2025

## Page 5

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
FIGURE 4. Yearly trend in published articles on explainable artificial intelligence (2014–2024).
FIGURE 5. Prisma flow diagram of the review.
European Union’s suggestions regarding AI regulation high-
light the significance of transparency and accountability in
AI decision-making, a notable move towards establishing
requirements for explainability [21]. Concurrently with these
developments, the academic world is striving to create stan-
dards for successful explanations. Research in 2021 suggests
that explanations in XAI should be customized based on the
user’s circumstances and mental capacities, emphasizing the
significance of user-focused design [22]. This change in focus
on human factors in AI interactions signifies a more detailed
method of creating transparent systems.
As we gaze ahead, the XAI field keeps developing. The
latest developments in natural language processing (NLP)and interpretability techniques are focused on increasing the
understanding of intricate models. A recent study (2021)
proposes that enhancing human-AI collaboration could be
improved by incorporating explainability into current AI
systems [23]. Moreover, new technologies like interpretable
reinforcement learning suggest a possibility of increasing
transparency in even the most intricate decision-making
processes [24]. In summary, XAI’s historical background
shows its shift from being an afterthought in AI develop-
ment to a vital necessity for responsible AI implementation.
As AI technologies progress, incorporating explainability
will become crucial for building trust, guaranteeing fairness,
and encouraging ethical behaviours in AI programs.
III. KEY CONCEPTS IN EXPLAINABILITY
In the field of XAI, transparency and interpretability are
key factors in influencing how users perceive and trust AI
systems. Although these terms are commonly swapped out,
they cover different parts of the AI explanation field that are
essential for creating ethical AI applications.
A. TRANSPARENCY
Transparency is the degree to which users and stakehold-
ers can see and comprehend the internal operations of an
AI system. It stresses the importance of transparency in
the functioning of a model, which includes the algorithms
employed, the data analyzed, and the decision-making pro-
cess taken. Transparency can include offering visibility into
a model structure, data movement, and the impact of partic-
ular attributes on results. An AI model that is seen as more
transparent is one that provides a transparent presentation of
VOLUME 13, 2025 41115

## Page 6

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 1. Electronic database search.
its data processing steps and decision criteria. A study con-
ducted by Van der Waa and colleagues in 2023 emphasizes
the importance of transparency in establishing trust among
users, especially in critical fields such as healthcare and
finance, where comprehending decision-making processes is
crucial [25].
B. INTERPRETABILITY
Interpretability, conversely, pertains to how well a person
can understand the significance of a model’s predictions
or choices [26]. This idea centers on humans’ capacity to
understand the outputs of an AI model and the reasoning
behind them. Interpretability frequently includes simplifyingTABLE 2. Search queries used for the review paper.
intricate models into more comprehensible formats or offer-
ing explanations that clarify the rationale behind a specific
decision. Methods like LIME and SHAP are categorized in
this group because they produce explanations that emphasize
the importance of features in individual predictions [27].
Recent research conducted in 2023 highlights that even if
a model is transparent, it may not be interpretable if it
learns relationships that are too intricate for humans to
understand [28], [113].
41116 VOLUME 13, 2025

## Page 7

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 3. List of inclusion and exclusion criteria.
The differentiation between transparency and interpretabil-
ity is crucial, as each concept tackles unique obstacles in
XAI. For example, a model may have a clear design yet
generate results that are hard for users to understand. On the
other hand, a basic model might be understandable but not
have clear visibility into its inner mechanisms [29]. A study
conducted in 2023 indicates that decision trees, although
generally easy to understand because of their simple logic,
may not consistently offer the required level of transparency
in terms of the data utilized for their training [30], [27].
The interaction between these two ideas also underscores
the compromises frequently seen in model construction.
A study has observed that enhancing the clarity of a model
may occasionally reduce its performance or increase its com-
plexity, prompting thoughtful deliberation in the design of
AI systems [31]. As a result, it is crucial to find a bal-
ance between transparency and interpretability when creating
AI systems to ensure they are both efficient and reliable.
Additionally, there is a growing emphasis in regulatory
frameworks and ethical guidelines on the significance of
transparency and interpretability in AI systems. The pro-
posed regulations on AI by the European Union emphasize
the importance of users being able to comprehend how
FIGURE 6. Accuracy vs. interpretability for different machine learning
models. Adapted from [118].
decisions are made, highlighting the significance of these
ideas in the responsible deployment of AI [32]. In summary,
comprehending the distinctions between transparency and
interpretability is crucial for the progress of XAI. Ensuring
trust and effective engagement with AI systems will be vital
as AI technologies progress, requiring transparency and inter-
pretability to promote ethical and responsible AI practices.
Fig. 6shows the accuracy vs interpretability for different
machine learning models.
IV. TYPES OF EXPLANATIONS (GLOBAL VS LOCAL
EXPLANATION)
Understanding the various types of explanations in the field of
XAI is essential for gaining insight into the decision-making
process of AI models. Global explanations and local expla-
nations are the two main types of explanations, each having
distinct purposes and focusing on specific aspects of model
interpretability.
A. GLOBAL EXPLANATIONS
Global Explanations seek to offer a comprehensive grasp
of how an AI model functions with every potential input.
These descriptions centre on the overall conduct and trends
of the model, providing an understanding of characteristics
that have the greatest impact on predicting outcomes. For
instance, explanation methods on a worldwide scale could
display the importance of each feature throughout a dataset,
aiding users in understanding the role of various attributes in
the model’s predictions overall. The latest studies highlight
the importance of global explanations in grasping model
behaviour as a whole, especially in fields such as finance and
healthcare where recognizing systemic biases is crucial [33].
1) LOCAL EXPLANATIONS
Conversely, Local Explanations aim to comprehend specific
predictions generated by the model. They offer explanations
for why a certain choice was made in a particular situation,
aiding users in trusting and verifying the model’s results
in real-life situations. Methods like LIME and SHAP are
VOLUME 13, 2025 41117

## Page 8

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
commonly used for creating explanations at a local level.
These techniques demonstrate how each characteristic con-
tributes to the model’s determination for a certain input [34].
Research shows that local explanations are crucial for appli-
cations like criminal justice or medical diagnostics as they
can improve user trust by offering context-specific insights,
thus enhancing accountability [35].
The difference between explanations at a global and local
level demonstrates a balance in how understandable AI
systems are. Although global explanations give a general
understanding of model behaviour, they may lack the detailed
insights necessary for precise predictions [36]. On the flip
side, individual decisions can be clarified by local expla-
nations, but they might not showcase the model’s complete
reasoning. There are cases in which local justifications could
be deceptive if the overall model performance varies greatly
from particular cases, underlining the importance of a well-
rounded strategy [37].
Recent studies also emphasize the significance of incorpo-
rating both types of explanations to fully grasp AI models.
A method that integrates global and local explanations offers
a deeper insight into model behaviour. This enables users to
comprehend how specific predictions align with the overall
functioning of the model [38]. This two-sided method can
assist users in recognizing possible irregularities or prejudices
in individual forecasts while also staying mindful of gen-
eral patterns. Moreover, user requirements and contexts can
impact the decision between global and local explanations.
In critical scenarios like healthcare, where it is crucial to com-
prehend individual patient choices, local explanations may be
given priority. On the other hand, industries such as finance
could gain advantages from worldwide explanations that pin-
point systemic risks or biases across extensive datasets [39].
Ultimately, global and local explanations are vital aspects of
XAI, catering to distinct user requirements and situations.
By comprehending the capabilities and restrictions of each
kind of explanation, developers, and stakeholders can develop
AI systems that are more efficient and reliable, thus advanc-
ing ethical and responsible AI practices [114].
V. TECHNIQUES FOR XAI
A. MODEL-AGNOSTIC METHODS (LIME, SHAP)
Methods that are not specific to a particular model are
essential in the field of XAI, enabling the explanation of pre-
dictions from any machine learning model without the need
to change the model’s structure. Two well-known methods in
this field are LIME and SHAP, both of which have received
significant attention in recent years due to extensive research.
•LIME:
LIME is centred on producing explanations at a local level
by estimating intricate models with more straightforward,
understandable models near the specific instance being pre-
dicted. The main concept involves altering the input data and
evaluating how these alterations impact the predictions. This
approach involves employing a weighted linear model thatadjusts the perturbed data, with the weighting based on how
close the perturbed instances are to the original input. A study
reveals that LIME is efficient in multiple scenarios, proving
its ability to offer a valuable understanding of the functioning
of intricate models like deep neural networks and ensemble
methods [40]. The authors emphasize that LIME’s effective-
ness can vary depending on the perturbation method and the
number of samples employed, impacting the explanations
produced.
•SHAP:
SHAP builds upon LIME’s concepts by incorporating coop-
erative game theory to offer a comprehensive metric for
feature significance. It determines how much each feature
contributes to a prediction by calculating Shapley values,
which distribute the prediction fairly among the features
according to their contributions in all possible feature com-
binations. A study conducted highlights that SHAP offers
interpretability on both a local and global scale by com-
bining insights from individual features to comprehend the
overall behaviour of a model [41]. The research emphasizes
the resilience of SHAP, showing that it is more stable with
regard to model-specific traits when compared to alternative
methods.
Both LIME and SHAP come with their own unique bene-
fits and drawbacks that users need to take into account. LIME
is both efficient in terms of computing resources and simple
to deploy, making it well-suited for use in real-time scenarios.
Nevertheless, it may generate inconsistent interpretations in
cases where the model behaves in a complex manner or if
the adjustments are not carefully selected. On the other hand,
even though SHAP offers reliable and theoretically grounded
explanations for important decision-making processes, its
computational demands may be significant, especially for
models with a large number of features [42].
Recent developments have aimed to enhance the effec-
tiveness and expandability of these techniques. It sug-
gests modifications to SHAP that utilize sampling methods
to decrease computational burden without compromising
accuracy, enabling the use of SHAP in extensive appli-
cations [43]. Likewise, adjustments to LIME have been
investigated to improve its resilience and versatility in various
fields.
Both techniques have been utilized in a wide range of
areas such as healthcare, finance, and criminal justice, where
having an insight into model predictions is essential. Both
LIME and SHAP can be used to improve transparency in
medical diagnosis systems, promoting trust and accountabil-
ity in AI-based healthcare solutions [44].
To summarize, model-agnostic techniques such as LIME
and SHAP are crucial for advancing interpretable AI by
providing an understanding of how complex models make
decisions. As research advances, ongoing enhancements in
the effectiveness, resilience, and versatility of these tech-
niques will continue to increase their usefulness in supporting
transparency and accountability in AI systems.
41118 VOLUME 13, 2025

## Page 9

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
B. MODEL-SPECIFIC APPROACHES (DECISION TREES,
INTERPRETABLE NEURAL NETWORKS)
Specialized methods in XAI use the unique characteristics of
specific machine learning models to improve interpretability.
Different from model-agnostic techniques, these strategies
are customized for particular algorithms and frequently pro-
vide a clearer understanding of decision-making processes.
Decision trees and interpretable neural networks are two
significant instances of model-specific approaches.
•Decision Trees:
Decision Trees are considered one of the most straight-
forward and easily understandable models in the field of
machine learning. They portray choices as a sequence of
diverging paths determined by feature values, enabling users
to easily track the decision-making process. Decision trees
are interpretable because of their visual layout, with every
node symbolizing a feature and each branch symbolizing a
decision rule [45]. A new study emphasizes that decision trees
are not just simple to grasp but also capable of effectively
managing both categorical and continuous data, demonstrat-
ing their adaptability for diverse uses. Nevertheless, the
writers also point out that decision trees may experience
overfitting if they become too deep, resulting in intricate
models that could compromise their interpretability [46].
Several methods have been suggested to improve decision
trees’ performance and interpretability in order to tackle these
issues. For example, methods such as Random Forests use a
combination of multiple decision trees to enhance predictive
accuracy while still allowing for some level of interpretabil-
ity. Nonetheless, as noted in the study, this results in reduced
transparency, making it harder for users to understand the
collective decision-making process [47].
•Interpretable Neural Networks:
Interpretable AI networks are a major step forward in the
development of XAI. Conventional deep learning models,
while effective, frequently function as ‘‘black boxes’’ with
intricate structures that impede interpretability. In response to
this issue, scientists have created specialized structures with
the aim of being easier to understand. One instance is the
utilization of attention mechanisms in neural networks, which
enables models to emphasize important characteristics during
prediction [48]. Attention-based models can improve inter-
pretability without greatly impacting performance by identi-
fying the most important features in decision-making [49].
Furthermore, methods like ‘‘glass-box’’ neural networks
strive to blend the capabilities of deep learning with explain-
ability. These models have a structure that increases the
transparency of their decision-making processes [50]. These
models can be taught to maintain the simplicity of sim-
pler models, yet still reach the efficiency of conventional
deep neural networks [51]. The importance of finding a
balance between complexity and interpretability is essen-
tial, particularly in critical fields such as healthcare and
finance. Model-specific methodologies are applied in dif-
ferent fields, with decision trees commonly used in financefor credit evaluation and risk analysis because of their clear-
ness. On the other hand, interpretable neural networks have
been applied in areas like image classification and natural
language processing, where it is crucial to comprehend the
factors that impact predictions. Interpretable models are cru-
cial for implementing AI systems, stating that transparency
can result in higher user trust and improved decision-making
results [52].
In summary, decision trees and interpretable neural net-
works are model-specific approaches that provide important
frameworks for improving explainability in AI systems.
By utilizing the frameworks of these models, scientists can
develop systems that are not just strong in performance but
also clear and comprehensible to users. As the need for AI
that is accountable and interpretable increases, these meth-
ods will be essential in the responsible advancement of AI
technologies.
C. VISUAL AND INTERACTIVE EXPLANATIONS
Visual and interactive demonstrations are crucial in improv-
ing the understandability of AI systems, enabling users to
interact with the model’s choices in a more intuitive and
comprehensible way. These methods use visuals and input
from users to effectively communicate complex information
about model behaviour and predictions.
•Visual Explanations:
Visual explanations use visual representations to show how
features impact model predictions. Methods like feature
importance plots, partial dependence plots, and decision
boundary visualizations help users understand the connection
between input features and output predictions efficiently [53].
A new study in 2024 shows that visual explanations can
greatly help in comprehending how models work, partic-
ularly for users lacking technical knowledge. The authors
stress that successful visualizations can narrow the divide
between intricate model results and user understanding,
ultimately building trust in AI systems [54]. A common
approach for visual interpretations involves utilizing saliency
maps, especially when utilizing deep learning models on
image data [55]. Saliency maps show which pixels in an
image have the biggest impact on the model’s predictions,
offering an understanding of the key factors for decision-
making. Research was conducted on how saliency maps can
enhance the interpretability of convolutional neural networks
(CNNs) by visually displaying feature importance, leading
to improved comprehension in fields such as medical image
analysis [56].
•Interactive Explanations:
Interactive Explanations improve user experience by allow-
ing them to actively engage in the process of explanation.
These techniques enable users to modify input traits and
observe in real time how predictions are affected. This
feedback loop, which is interactive, has the potential to signif-
icantly enhance user engagement and understanding. It was
discovered that interactive visualizations can boost model
VOLUME 13, 2025 41119

## Page 10

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 4. Comparative analysis of models.
comprehension by allowing users to assess how different
inputs affect outputs, leading to increased trust and under-
standing of the models [57].
For example, tools with sliders to adjust feature values
and show instant prediction changes can offer users an effec-
tive means to investigate model dynamics. This approach
improves understanding and enables users to detect any pos-
sible biases or anomalies in the model. The writers proposethat interactive tools are especially useful in fields such as
finance and healthcare, where grasping the reasoning behind
choices is crucial for responsibility [58].
Moreover, combining interactive explanations with natural
language processing (NLP) can enhance user interactions
by making them more intuitive. For instance, platforms
that provide written explanations in addition to visual
representations can accommodate various user preferences
and improve overall comprehension [59]. Recent research
demonstrates that the combination of visual and textual expla-
nations can enhance understanding and confidence in AI
systems, especially for individuals without expertise in the
field [60].
To summarize, visual and interactive explanations are a
crucial development in the realm of XAI. These methods
improve transparency and build trust by allowing users to
see and engage with how AI systems make decisions. As AI
technologies progress, it is crucial to create advanced visual
and interactive tools to help users effectively interact with and
comprehend AI systems.
VI. LITERATURE REVIEWS
A. XAI IN ENVIRONMENT
XAI has been increasingly applied across various domains,
showing utility in addressing sector-specific challenges. Chen
and Mason [61] discuss the use of XAI in the building of
a lexicon for the classification of job adverts into green
or traditional energy. They use XAI together with human
expertise to build an accurate and detailed lexicon for job
categorization, showing differences between the green and
traditional energy industries in type, occupation, and geo-
graphics. This XAI-orientated approach brings the insights
needed to facilitate necessary transitions in the workforce as
they support the shift toward green energy.
Applications of XAI in energy and environmental science
further stress that in complex machine learning models, there
is a strong need for transparency and interpretability. This is
a recent review focusing on XAI in power systems as most
power models are, by nature, ‘‘black box’’ models, such that
most energy professionals depend on the models for critical
functions such as grid stability and energy forecasting. The
existing XAI techniques cited above and recent studies as
well as future research direction areas call for even more
model-agnostic and standard explainability methods. Such
an evaluation framework [63] was constructed for climate
science to help in the choice of appropriate XAI methods with
regard to robustness, faithfulness, and complexity. Indeed,
method-specific evaluations promote a better reliability of
climate models. Another research [64] uses XAI to repro-
duce European wildfire events, and SHAP identifies the
environmental factors, such as land surface temperature and
solar radiation, which determine the likelihood of wildfires,
and such factors vary by region in Europe. This helps to
understand the drivers of wildfires, which is important in
formulating effective prevention strategies.
41120 VOLUME 13, 2025

## Page 11

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
B. XAI IN EDUCATION
XAI has become a new trend in educational spaces because
AI systems are being understood and explained more to
students, teachers, and even school administrations. A struc-
tured framework for introducing XAI into educational tools
is described in Explainable Artificial Intelligence in Edu-
cation [65] as XAI-ED. The application of XAI to deliver
explainable feedback and recommendations shall be demon-
strated through case studies on tools such as RiPPLE, FUMA,
and AcaWriter, which rely on techniques such as natural
language processing, clustering, and rule-based learning.
Although deep models are powerful in making predictive
calls, the authors conclude that such post-hoc XAI tools as
feature relevance scores and surrogate models significantly
add to the transparency of making the model while being as
simple as needed [65].
Likewise, another research study discusses the growing
trend of XAI in LMS and EDM while underscoring explain-
ability demands for the learning and teaching parties as
well [66]. The developed research categorizes multiple XAI
approaches with their design guidelines and potential mis-
use areas. Other studies emphasize that XAI is crucial in
enhancing the personal learning outcome and methods LIME,
SHAP, and attention mechanisms are identified to make AI
decisions clearer and more engaging for students [67]. Other
XAI methods, such as Belief Rule Base (BRB) and SP-
LIME, have been applied in determining factors that affect
the study interests of engineering students, with PCA clus-
tering of students based on interest levels, which helps in the
design of curricula [68]. Collectively, these studies highlight
the prospects of XAI in improving educational tools with
explanations for informed decision-making and engagement
in a variety of educational settings.
C. XAI IN SOCIAL MEDIA
The other role of XAI in transparency and interpretabil-
ity for detecting misinformation and hate speech on social
media is as follows: A survey of XAI models categorized
the techniques for content moderation while emphasizing
transparency as necessary to build user trust in sensitive
AI applications [69]. Some studies especially employed the
LSTM and BERT for hate speech classification but with
Local Interpretable Model-Agnostic Explanations to make
the decision of the AI clearer since this is something impor-
tant to handle in working with sensitive content [70]. Another
DANN-based is used in developing cross-platform misinfor-
mation detection systems integrating the LIME to increase
explainability among different contexts found in social media
systems [71].
In addition, the concept of ‘‘social explanation’’ enhances
XAI by considering socio-contextual cues, such as user
engagement metrics and diffusion patterns. This allows the
approach to make better explanations than simple content
analysis as to what spreads misinformation; beyond sim-
ple content analysis. In this, the approach brings forth anunderstanding of the higher social influences that may find a
role in spreading the information and enhances the reliability
of AI decisions about its users [72].
D. XAI IN CYBERSECURITY
XAI improves transparency in cybersecurity activities such as
malware detection, intrusion detection, and network anomaly
detection. Zhang et al. [88] endorse SHAP for malware
detection, revealing feature importance to clarify model deci-
sions. Permutation Importance (PI) was found to be useful
in intrusion detection by Hariharan et al. [89], providing
global explainability through the ranking of significant fea-
tures. Šarčević et al. [90] applied if-then decision tree rules
in network security, providing rule-based classifications for
complex datasets. Saeed and Omlin [91]explored TreeSHAP
in real-world malware detection, noting its interpretability
advantages but limited analyst acceptance due to usability
challenges, underscoring the importance of seamless XAI
integration. Together, these models highlight XAI’s role
in enhancing interpretability and supporting cybersecurity
decision-making in critical applications.
E. XAI IN FINANCE
XAI now brings accountability and transparency to the com-
plex AI models widely applied in high-stake applications,
such as managing risks, credit scoring, and fraud detection,
all for the financial industry’s benefit. Weber, Carl, and Hinz,
[84]offer the readers a comprehensive overview and detailed
review of several existing techniques, including SHAP and
LIME, all the while highlighting how each could be applied
in specific portfolios and credit risk assessments. Awosika
et al. [85] present an FL and XAI framework for finan-
cial institutions to collectively detect fraudulent activities
while respecting individual information privacy and enabling
explainable predictive results.
Soundararajan and Shenbagaraman [86] propose a novel
integration of XAI with blockchain technology, using the
immutable ledger for secure and transparent records of AI
model decisions, which supports a traceable decision-making
process in predictive modeling. Finally, Bussmann et al.
[87] have presented SHAP-based models pertaining to the
concept of lending platforms based on peer-to-peer wherein
the Shapley values were used via XGBoost, rendering it
highly valuable for in-depth insight generation into the
creditworthiness of a borrower. These studies collectively
emphasize XAI’s potential to enhance model transparency
and foster trust and regulatory compliance in various finan-
cial applications that support more responsible, data-driven
decision-making in the finance industry.
F. XAI IN LAW
The application of XAI in the legal domain has emerged as
a vital area of research, addressing the need for transparency,
accountability, and fairness in AI systems influencing judi-
cial and legal decision-making processes. As AI becomes
VOLUME 13, 2025 41121

## Page 12

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
integral to various legal functions—such as contract analysis,
evidentiary assessment, and even judicial decision support—
the need for explainable, interpretable models is critical.
XAI enables legal stakeholders to understand the rationale
behind AI-generated insights, building trust and supporting
fairer outcomes. According to Hacker et al. [92], XAI can
help navigate legal defensibility and liability concerns by
making decision processes transparent, especially in com-
plex areas like contract and tort law, where accountability is
essential.Similarly, Richmond et al. [93] highlight that XAI
can facilitate the interpretation of AI-generated evidence,
ensuring legal practitioners can scrutinize the reliability and
relevance of AI-driven insights. This interpretability is crucial
in legal settings, where AI may play a role in high-stakes
decisions that require a clear and understandable rationale,
promoting procedural fairness. Post-hoc explainability tech-
niques, such as those discussed in Vale et al. [94], further
emphasize XAI’s adaptability, showing how techniques like
Local Interpretable Model-agnostic Explanations (LIME)
can offer localized insights into complex legal cases. The
overall adoption of XAI in law is positioned to transform
traditional legal practices by aligning AI applications with
essential legal principles. Through XAI, the legal sector can
incorporate AI advancements while safeguarding values like
transparency, fairness, and accountability, ensuring that AI
technologies are not only technically proficient but also ethi-
cally responsible and legally compliant.
G. XAI IN AGRICULTURE
XAI is becoming increasingly necessary in the agricultural
sector as it allows for making complex decisions to optimize
crop yields while managing resources and leads to supporting
sustainable practices. XAI enables the explanation of recom-
mendations that can be made with AI for more actionable
advice in decision-making, and this will prove very essential
in industries whose decisions are environmentally dependent
and changeable through seasons, soil conditions, and so on.
As mentioned in [82], XAI enhances trust and usability in
crop recommendation systems, as it provides farmers with the
ability to interpret the model’s predictions based on specific
agricultural needs. Interpretability, therefore, inspires confi-
dence among the users because they can verify and enhance
AI-based advice with clear insight.
Similarly, in [83], XAI models, especially decision-tree
approaches, provide understandable explanations that will
enable farmers to know what factors, such as the quality
of soil and the climate, influence the suggested crops. This
is not only a way of building trust but also a way through
which decisions can be well-informed, depending on regional
conditions. The use of XAI in agricultural AI applications
illustrates its broader role in advancing precision farming,
supporting sustainable practices, and enabling farmers to
make data-driven decisions with greater clarity and assur-
ance. Together, these studies underscore the value of XAI in
making AI solutions both practical and accountable within
agriculture.H. XAI IN HEALTHCARE
XAI is increasingly pivotal in healthcare, enhancing trans-
parency and clinician trust by clarifying complex model
decisions. Techniques like SHAP and LIME are widely
used, with each offering unique advantages and limitations.
SHAP provides consistent, detailed explanations by attribut-
ing contributions of individual features to predictions, but it is
computationally demanding. LIME, on the other hand, offers
flexible, model-agnostic insights suitable for general use but
can be inconsistent with high-dimensional data [75], [80],
[84]. For imaging diagnostics, Class Activation Mapping
(CAM) and Grad-CAM enhance interpretability by highlight-
ing critical areas in medical images, assisting in cancer and
disease identification. However, these techniques are limited
to convolutional neural networks (CNNs) and may not local-
ize specific details effectively [79], [83]. Federated Transfer
Learning (FTL) supports privacy-preserving model training
across decentralized healthcare systems, facilitating collab-
oration while safeguarding patient data, though it presents
challenges in data integrity maintenance across sites [75].
Additionally, interpretable models like Decision Trees and
Bayesian Networks offer transparent decision paths, benefi-
cial for precision medicine applications, yet they often lack
scalability in larger datasets [81]. Counterfactual explana-
tions, providing ‘‘what-if’’ scenarios, support causal analysis
in clinical settings but are challenging to implement with
complex clinical data [77], [83]. Attention Mechanisms and
Saliency Maps also aid image interpretation by emphasizing
critical regions in diagnostics, though they may oversimplify
complex data dependencies [82], [115]. In healthcare, XAI
must balance interpretability with predictive accuracy, as sim-
pler models often trade off performance. The choice of XAI
methods should consider clinical relevance, data complexity,
and computational feasibility to ensure effective, trustworthy
AI integration [79], [83].
Similarly, Okada, Ning, and Ong explore XAI in emer-
gency medicine, emphasizing enhanced triage, efficiency,
and clinical decision-making. XAI techniques like SHAP
and LIME clarify feature relevance and model transparency,
building clinician trust by justifying the previously doubt-
ful ‘black-box’ calculations [115]. The authors also discuss
challenges such as real-time explainability in high-pressure
scenarios like resuscitation and the perception gap between
clinicians and AI developers. They highlight the impor-
tance of establishing standardized metrics to evaluate the
effectiveness of XAI models and fostering multidisciplinary
collaboration [110], [119].
VII. CHALLENGES IN XAI
A. INTRICACY OF MODELS
Contemporary AI models, particularly deep learning net-
works, are highly intricate and function using millions
of variables, which renders them difficult to comprehend.
Although techniques such as saliency maps and attention
mechanisms provide a degree of clarity, they frequently
41122 VOLUME 13, 2025

## Page 13

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
FIGURE 7. Percentage of XAI in Different D.
do not completely clarify how a model reaches its conclu-
sions. As these models become more powerful and precise,
understanding their decision-making processes grows more
difficult. This creates a challenge in making the model sim-
pler for increased clarity might result in lower effectiveness,
especially in domains where precision is crucial [92], [93].
B. BALANCING ACCURACY AND LUCIDITY
A major difficulty in AI is reaching a harmony between
accuracy and comprehensibility. Typically, intricate models
such as deep neural networks tend to be more challenging to
interpret because of their complexity. Models that are simpler
to understand might be less intricate, but they often fail to
deliver the same degree of performance [94]. This agreement
presents a challenge, particularly in essential areas such as
healthcare or finance, where precision and clarity are vital.
Achieving a balance between efficiency and transparency
is critical yet challenging, since enhancing one frequently
necessitates compromising the other.
C. INTRICACY OF MODELS
Contemporary AI models, particularly deep learning net-
works, are highly intricate and function using millions
of variables, which renders them difficult to comprehend.
Although techniques such as saliency maps and attention
mechanisms provide a degree of clarity, they frequently
do not completely clarify how a model reaches its conclu-
sions. As these models become more powerful and precise,
understanding their decision-making processes grows more
difficult. This creates a challenge in making the model sim-
pler for increased clarity might result in lower effectiveness,
especially in domains where precision is crucial [92], [93].
D. BALANCING ACCURACY AND LUCIDITY
A major difficulty in AI is reaching a harmony between
accuracy and comprehensibility. Typically, intricate models
such as deep neural networks tend to be more challenging to
interpret because of their complexity. Models that are simpler
to understand might be less intricate, but they often fail to
deliver the same degree of performance [94]. This agreement
presents a challenge, particularly in essential areas such ashealthcare or finance, where precision and clarity are vital.
Achieving a balance between efficiency and transparency
is critical yet challenging, since enhancing one frequently
necessitates compromising the other.
E. ETHICAL CONSIDERATIONS
XAI must address ethical issues, particularly those related to
bias and fairness. AI models often learn from historical data
that can reflect existing societal biases, leading to skewed
results. Without clear explanations, these biases might go
unnoticed and keep affecting marginalized groups [95]. For
example, biased AI in hiring or loaning could perpetu-
ate disparities. It is essential to develop XAI systems that
explain decisions transparently while promoting fairness and
accountability, fostering positive and ethical outcomes for
every user while reducing possible harm [96].
F. ISSUES WITH SCALING
As AI models grow in scale and intricacy, providing real-time
explanations becomes increasingly difficult. More sophisti-
cated models necessitate significant computational resources
to generate predictions and explanations, making the effi-
cient scaling of these systems more challenging. As models
increase in size, the cost of generating accurate explanations
becomes a constraint, especially when rapid decision-making
is essential. The goal is to develop scalable methods that
maintain high effectiveness while providing clear and timely
explanations, even as models grow in complexity and
size[97].
G. DOMAIN-SPECIFIC CHALLENGES
Different industries face unique challenges in implementing
XAI. For example, in the medical sector, AI systems ought to
deliver explanations that are clear to healthcare professionals
while complying with strict privacy regulations. In finance,
transparency is vital for fostering fair decision-making and
complying with regulations. Each sector possesses distinct
requirements and constraints, from data privacy to regula-
tory rules, suggesting that XAI solutions should be tailored
to meet the particular demands of that sector. This adds
complexity to creating universal XAI tools, as they must
be customized to meet different industry standards and user
needs [98], [99].
H. CONSTRAINTS OF USER UNDERSTANDING
Even when AI systems provide explanations, these may not
be understood by the intended users. Many end-users, par-
ticularly those without technical expertise, may struggle to
comprehend complex AI outcomes. For instance, a physician
might struggle to grasp how a model arrives at its conclusions
if it relies on intricate mathematical principles [100]. For
explanations to be truly helpful, they must be articulated
clearly and customized to match the user’s understanding
level. Providing a clear explanation without excessive sim-
plicity is essential, as it fosters users’ trust and motivates
VOLUME 13, 2025 41123

## Page 14

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 5. Comparison of deep learning and XAI models across various domains.
41124 VOLUME 13, 2025

## Page 15

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 5. (Continued.) Comparison of deep learning and XAI models across various domains.
VOLUME 13, 2025 41125

## Page 16

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 5. (Continued.) Comparison of deep learning and XAI models across various domains.
41126 VOLUME 13, 2025

## Page 17

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 5. (Continued.) Comparison of deep learning and XAI models across various domains.
VOLUME 13, 2025 41127

## Page 18

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 5. (Continued.) Comparison of deep learning and XAI models across various domains.
41128 VOLUME 13, 2025

## Page 19

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 5. (Continued.) Comparison of deep learning and XAI models across various domains.
VOLUME 13, 2025 41129

## Page 20

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 5. (Continued.) Comparison of deep learning and XAI models across various domains.
41130 VOLUME 13, 2025

## Page 21

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 5. (Continued.) Comparison of deep learning and XAI models across various domains.
VOLUME 13, 2025 41131

## Page 22

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 5. (Continued.) Comparison of deep learning and XAI models across various domains.
41132 VOLUME 13, 2025

## Page 23

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 5. (Continued.) Comparison of deep learning and XAI models across various domains.
VOLUME 13, 2025 41133

## Page 24

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 5. (Continued.) Comparison of deep learning and XAI models across various domains.
41134 VOLUME 13, 2025

## Page 25

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 5. (Continued.) Comparison of deep learning and XAI models across various domains.
VOLUME 13, 2025 41135

## Page 26

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
TABLE 5. (Continued.) Comparison of deep learning and XAI models across various domains.
them to react favorably to the insights presented by the AI
system [101].
I. ALTERING FEATURES OF MODELS
AI models rarely stay unchanged—they are continually
updated to improve performance or adapt to new data. This
evolving nature poses difficulties in delivering consistent
explanations over time. As models develop, their reasoning
strategies may change, leading to a possible decline in the
significance of the methods used to explain them [102]. This
creates a challenge in keeping explanations up-to-date and
relevant as the model progresses. Developing flexible and
adaptable explanation techniques that can keep up with these
alterations is essential for ensuring the clarity and depend-
ability of AI systems over their entire lifespan [103].
J. ABSENCE OF STANDARDIZATION
There is no widely accepted framework for developing XAI,
resulting in confusion and inconsistency within the domain.
Various sectors are utilizing different strategies; however, the
lack of a unified framework hinders the assessment or com-
parison of these approaches. The absence of standardization
hampers developers in selecting the appropriate method and
users in trusting the outcomes. Creating a common frame-
work would improve development and guarantee that XAI
solutions are more efficient, uniform, and simpler to apply
across various sectors [91].
K. FINDING EQUILIBRIUM BETWEEN OPENNESS AND
SAFETY
A significant difficulty in AI is achieving harmony between
safety and transparency. While providing users with a clear
understanding of how a model arrives at its results is impor-
tant, revealing too much information about a model’s inner
workings could expose vulnerabilities or lead to misuse ofintellectual property. For example, too much transparency in
a financial model could enable harmful individuals to change
outcomes. The goal is to offer enough understanding for users
to trust the model while protecting sensitive information and
intellectual property. Attaining this balance is crucial for the
effectiveness [104], [105].
L. ASSESSING EFFICIENCY
Assessing the effectiveness of XAI presents challenges since,
in contrast to conventional models that depend on metrics
such as accuracy, there is no uniform method to evaluate
the quality of explanations. The success of an explanation
relies on elements such as its clarity, significance, and the
user’s comprehension [106]. Metrics need to be defined to
evaluate both the precision of the explanation (how effec-
tively it reflects the model’s decision-making) and its clarity
(how easily the user comprehends it). Creating depend-
able, context-oriented metrics is crucial for enhancing and
assessing XAI techniques, guaranteeing they address the
requirements of both developers and users [107], [109]
VIII. CONCLUSION
XAI is pivotal in addressing the transparency and trust chal-
lenges inherent in AI systems, especially in sectors where
decisions have profound implications, such as healthcare,
finance, and law. This review has explored the develop-
ment and significance of XAI, evaluating key techniques like
SHAP, LIME, CAM, and Grad-CAM that strive to make
AI’s decision-making processes comprehensible to a diverse
range of users. By fostering transparency, these methods
enable stakeholders to better understand, trust, and respon-
sibly employ AI systems.
Despite the advancements, challenges persist in making
XAI both scalable and accessible. For instance, balancing
interpretability with the high performance of complex models
41136 VOLUME 13, 2025

## Page 27

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
remains a crucial concern, as does the need to reduce the
computational overhead associated with certain XAI tech-
niques. Future research could focus on developing more
efficient algorithms for interpretability, as well as creating
standardized frameworks to assess the fairness, robustness,
and reliability of XAI methods across different domains.
Moreover, the integration of ethical guidelines into XAI
frameworks remains vital for preventing biases and promot-
ing inclusivity in AI applications.
In shaping a future where AI is a trusted and beneficial
tool, XAI stands at the forefront of ethical AI advancement.
By continuing to refine these tools and make them accessible
to all, we can ensure that AI not only drives innovation but
also aligns with societal values. With focused efforts, XAI has
the potential to transform the relationship between humans
and AI, paving the way for a transparent, accountable, and
fair AI-driven world.
REFERENCES
[1] A. Kaplan and M. Haenlein, ‘‘Siri, siri, in my hand: Who’s the fairest in
the land? On the interpretations, illustrations, and implications of artificial
intelligence,’’ Bus. Horizons, vol. 62, no. 1, pp. 15–25, Jan. 2019, doi:
10.1016/j.bushor.2018.08.004.
[2] Abdullah, F. B. Ashraf, and N. S. Momo, ‘‘Comparative analysis on
prediction models with various data preprocessings in the progno-
sis of cervical cancer,’’ in Proc. 10th Int. Conf. Comput., Commun.
Netw. Technol. (ICCCNT), Jul. 2019, pp. 1–6, doi: 10.1109/ICC-
CNT45670.2019.8944850.
[3] F. B. Ashraf, M. S. R. Shafi, and M. R. Kabir, ‘‘Host trait predic-
tion from human microbiome data for colorectal cancer,’’ in Proc.
23rd Int. Conf. Comput. Inf. Technol. (ICCIT), Dec. 2020, pp. 1–5, doi:
10.1109/iccit51783.2020.9392731.
[4] M. U. Islam, M. M. Hossain, I. Hossain, and M. A. Kashem, ‘‘Dia-
beDetect: A novel decision tree-based approach for early prognosis
of diabetes,’’ in Proc. Int. Conf. Innov. Comput. Commun. Cham,
Switzerland: Springer, Aug. 2021, pp. 563–571, doi: 10.1007/978-981-
16-2597-8_48.
[5] S. M. Zobaed, M. Hassan, M. U. Islam, and M. E. Haque, Deep Learning
in IoT-Based Healthcare Applications. Boca Raton, FL, USA: CRC Press,
2021, pp. 183–200, doi: 10.1201/9781003032175-9.
[6] Md. T. Hoque, A. Islam, E. Ahmed, K. A. Mamun, and M. N. Huda,
‘‘Analyzing performance of different machine learning approaches with
Doc2vec for classifying sentiment of Bengali natural language,’’ in Proc.
Int. Conf. Electr., Comput. Commun. Eng. (ECCE), Feb. 2019, pp. 1–5,
doi:10.1109/ECACE.2019.8679272.
[7] M. F. Rabby, Y. Tu, M. I. Hossen, I. Lee, A. S. Maida, and X. Hei,
‘‘Stacked LSTM based deep recurrent neural network with Kalman
smoothing for blood glucose prediction,’’ BMC Med. Informat. Decis.
Making, vol. 21, no. 1, pp. 1–15, Dec. 2021, doi: 10.1186/s12911-021-
01462-5.
[8] A. I. Anik and A. Bunt, ‘‘Data-centric explanations: Explaining training
data of machine learning systems to promote transparency,’’ in Proc.
CHI Conf. Human Factors Comput. Syst., May 2021, pp. 1–13, doi:
10.1145/3411764.3445736.
[9] A. Adadi and M. Berrada, ‘‘Peeking inside the black-box: A sur-
vey on explainable artificial intelligence (XAI),’’ IEEE Access, vol. 6,
pp. 52138–52160, 2018, doi: 10.1109/ACCESS.2018.2870052.
[10] S. Dhanorkar, C. T. Wolf, K. Qian, A. Xu, L. Popa, and Y. Li, ‘‘Tutorial
on explainability for natural language processing,’’ in Proc. 1st Conf. Asia
Pacific Chapter Assoc. Comput. Linguistics, 10th Int. Joint Conf. Natural
Lang. Process., 2020, pp 447–459, doi: 10.1007/978-3-030-96630-0_1.
[11] R. Guidotti, A. Monreale, S. Ruggieri, F. Turini, F. Giannotti, and
D. Pedreschi, ‘‘A survey of methods for explaining black box mod-
els,’’ ACM Comput. Surv., vol. 51, no. 5, pp. 1–42, Sep. 2019, doi:
10.1145/3236009.
[12] D. Gunning, and D. Aha, ‘‘DARPA’s explainable artificial intelligence
(XAI) program,’’ AI Mag., vol. 40, no. 2, pp. 44–58, Sep. 2019, doi:
10.1609/aimag.v40i2.2850.[13] E. Tjoa and C. Guan, ‘‘A survey on explainable artificial intel-
ligence (XAI): Toward medical XAI,’’ IEEE Trans. Neural Netw.
Learn. Syst., vol. 32, no. 11, pp. 4793–4813, Nov. 2021, doi:
10.1109/TNNLS.2020.3027314.
[14] B. Goodman and S. Flaxman, ‘‘European union regulations on algorith-
mic decision making and a ‘right to explanation’’’ AI Mag., vol. 38, no. 3,
pp. 50–57, Sep. 2017, doi: 10.1609/aimag.v38i3.2741.
[15] Z. C. Lipton, ‘‘The mythos of model interpretability,’’ Commun. ACM,
vol. 59, no. 10, pp. 36–43, 2018, doi: 10.1145/3236386.3241340.
[16] A. B. Arrieta, N. Diaz-Rodriguez, A. Fumero, J. A. Carrasco,
and P. Gonzalez, ‘‘Explainable artificial intelligence (XAI):
Concepts, taxonomies, opportunities and threats,’’ Inf. Sci.,
vol. 570, pp. 100–120, Jun. 2020. [Online]. Available: https://www.
sciencedirect.com/science/article/abs/pii/S1566253519308103
[17] F. Doshi-Velez and B. Kim, ‘‘Towards a rigorous science of interpretable
machine learning,’’ in Proc. 34th Int. Conf. Mach. Learn. (ICML), vol. 70,
2017, pp. 2786–2795.
[18] J. Chen, L. Song, M. Wainwright, and M. Jordan, ‘‘Learning to explain:
An information-theoretic perspective on model interpretation,’’ in Proc.
37th Int. Conf. Mach. Learn. (ICML), 2020, pp. 1289–1298. [Online].
Available: https://proceedings.mlr.press/v80/chen18j/chen18j.pdf
[19] M. T. Daza and U. J. Ilozumba, ‘‘A survey of AI ethics in
business literature: Maps and trends between 2000 and 2021,’’
Frontiers Psychol., vol. 13, Dec. 20, 2000, Art. no. 1042661, doi:
10.3389/fpsyg.2022.1042661.
[20] Proposal for a Regulation Laying Down Harmonized Rules on Artificial
Intelligence (Artificial Intelligence Act), Eur. Commission, Russia, 2021.
[21] T. Miller, ‘‘Explanation in artificial intelligence: Insights from the social
sciences,’’ Artif. Intell. , vol. 267, pp. 1–38, Feb. 2019. [Online]. Available:
https://www.sciencedirect.com/science/article/pii/S0004370218305988
[22] F. Poursabzi-Sangdeh, D. G. Goldstein, J. M. Hofman, J. W. W. Vaughan,
and H. Wallach, ‘‘Manipulating and measuring model interpretability,’’ in
Proc. CHI Conf. Hum. Factors Comput. Syst., May 2021, pp. 1–52, doi:
10.1145/3411764.3445315.
[23] C. Glanois, P. Weng, M. Zimmer, D. Li, T. Yang, J. Hao, and W. Liu, ‘‘A
survey on interpretable reinforcement learning,’’ Mach. Learn., vol. 113,
no. 8, pp. 5847–5890, Aug. 2021.
[24] A. C. R. van Riel, J. Semeijn, W. Hammedi, and J. Henseler,
‘‘Technology-based service proposal screening and decision-making
effectiveness,’’ Manage. Decis., vol. 49, no. 5, pp. 762–783, May 2011.
[25] D. Bertsimas and V. Digalakis Jr., ‘‘Improving stability in decision tree
models,’’ 2023, arXiv:2305.17299.
[26] F. Fan, J. Xiong, M. Li, and G. Wang, ‘‘On interpretability of artificial
neural networks: A survey,’’ 2020, arXiv:2001.02522.
[27] L. H. Gilpin, D. Bau, B. Z. Yuan, A. Bajwa, M. Specter, and L. Kagal,
‘‘Explaining explanations: An overview of interpretability of machine
learning,’’ 2018, arXiv:1806.00069.
[28] L. H. Gilpin, A. R. Paley, M. A. Alam, S. Spurlock, and K. J. Hammond,
‘‘‘Explanation’ is not a technical term: The problem of ambiguity in
XAI,’’ 2022, arXiv:2207.00007.
[29] (2023). Requirements of Trustworthy AI . [Online]. Available: https://ec.
europa.eu/futurium/en/ai-alliance-consultation/guidelines/1.html
[30] M. Ribeiro, S. Singh, and C. Guestrin, ‘‘‘Why should i trust you?’:
Explaining the predictions of any classifier,’’ in Proc. Conf. North Amer.
Chapter Assoc. Comput. Linguistics, Demonstrations, 2016,
pp. 1135–1144. [Online]. Available: https://dl.acm.org/doi/pdf/10.1145/
2939672.2939778?
[31] P. West, X. Lu, N. Dziri, F. Brahman, L. Li, J. D. Hwang, L. Jiang,
J. Fisher, A. Ravichander, K. Chandu, B. Newman, P. W. Koh, A. Ettinger,
and Y. Choi, ‘‘The generative AI paradox: ‘What it can create, it may not
Understand,’’’ 2023, arXiv:2311.00059.
[32] P. Biecek and T. Burzykowski, ‘‘Local interpretable model-agnostic
explanations (LIME),’’ Informa, vol. 2021, pp. 107–123, Aug. 2021, doi:
10.1201/9780429027192-11.
[33] A. Carrillo, L. F. Cantú, and A. Noriega, ‘‘Individual explana-
tions in machine learning models: A survey for practitioners,’’ 2021,
arXiv:2104.04144.
[34] S. Mishra, S. Dutta, J. Long, and D. Magazzeni, ‘‘A survey on the
robustness of feature importance and counterfactual explanations,’’ 2021,
arXiv:2111.00358.
[35] G. Ras, N. Xie, M. van Gerven, and D. Doran, ‘‘Explainable deep learn-
ing: A field guide for the uninitiated,’’ 2020, arXiv:2004.14545.
VOLUME 13, 2025 41137

## Page 28

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
[36] J. Ribeiro, R. Silva, L. Cardoso, and R. Alves, ‘‘Does dataset com-
plexity matters for model explainers?’’ in Proc. IEEE Int. Conf.
Big Data (Big Data), Dec. 2021, pp. 5257–5265, doi: 10.1109/BIG-
DATA52589.2021.9671630.
[37] C. Rudin, ‘‘Stop explaining black box machine learning models for high
stakes decisions and use interpretable models instead,’’ Nature Mach.
Intell., vol. 1, no. 5, pp. 206–215, May 2019, doi: 10.1038/s42256-019-
0048-x.
[38] W. Samek, T. Wiegand, and K.-R. Müller, ‘‘Explainable artificial
intelligence: Understanding, visualizing and interpreting deep learning
models,’’ 2017, arXiv:1708.08296.
[39] L. Hu and K. Wang, ‘‘Computing SHAP efficiently using model structure
information,’’ 2023, arXiv:2309.02417.
[40] R. Jia, F. Wu, X. Sun, J. Xu, D. Dao, B. Kailkhura, C. Zhang, B. Li,
and D. Song, ‘‘Scalability vs. Utility: Do we have to sacrifice one for
the other in data importance quantification?’’ in Proc. IEEE/CVF Conf.
Comput. Vis. Pattern Recognit. (CVPR) , Jun. 2021, pp. 8235–8243, doi:
10.1109/CVPR46437.2021.00814.
[41] C. S. Kumar, M. N. S. Choudary, V. B. Bommineni, G. Tarun,
and T. Anjali, ‘‘Dimensionality reduction based on SHAP anal-
ysis: A simple and trustworthy approach,’’ in Proc. Int. Conf.
Commun. Signal Process. (ICCSP), Jul. 2020, pp. 558–560, doi:
10.1109/ICCSP48568.2020.9182109.
[42] R. B. Rafiq, F. Modave, S. Guha, and M. V. Albert, ‘‘Validation methods
to promote real-world applicability of machine learning in medicine,’’ in
Proc. 3rd Int. Conf. Digit. Med. Image Process. , Nov. 2020, pp. 13–19,
doi:10.1145/3441369.3441372.
[43] A. H. A. Rahnama and H. Boström, ‘‘A study of data and label shift in
the LIME framework,’’ 2019, arXiv:1910.14421.
[44] G. Brauwers and F. Frasincar, ‘‘A general survey on attention mecha-
nisms in deep learning,’’ IEEE Trans. Knowl. Data Eng., vol. 35, no. 4,
pp. 3279–3298, Apr. 2023, doi: 10.1109/TKDE.2021.3126456.
[45] A. Dorador, ‘‘Theoretical and empirical advances in forest pruning,’’
2024, arXiv:2401.05535.
[46] H. He, X. Li, G. Cheng, J. Shi, Y. Tong, G. Meng, V. Prinet, and
L. Weng, ‘‘Enhanced boundary learning for glass-like object segmenta-
tion,’’ in Proc. IEEE/CVF Int. Conf. Comput. Vis. (ICCV), Oct. 2021,
pp. 15839–15848, doi: 10.1109/ICCV48922.2021.01556.
[47] H. Lakkaraju, S. H. Bach, and J. Leskovec, ‘‘Interpretable deci-
sion sets,’’ in Proc. 22nd ACM SIGKDD Int. Conf. Knowl. Discov-
ery Data Mining, Aug. 2016, pp. 1675–1684, doi: 10.1145/2939672.
2939874.
[48] H. Lee and S. Kim, ‘‘Explaining neural networks using attentive knowl-
edge distillation,’’ Sensors, vol. 21, no. 4, p. 1280, Feb. 2021, doi:
10.3390/s21041280.
[49] J. Luo and S. Xu, ‘‘NCART: Neural classification and regression tree for
tabular data,’’ Pattern Recognit., vol. 154, Oct. 2024, Art. no. 110578,
doi:10.1016/j.patcog.2024.110578.
[50] P. Manaswini and J. S. Bhatt, ‘‘Towards glass-box CNNs,’’ 2021,
arXiv:2101.10443.
[51] A. Zou et al., ‘‘Representation engineering: A top-down approach to AI
transparency,’’ 2023, arXiv:2310.01405.
[52] Y. Li, M. Tofighi, J. Geng, V. Monga, and Y. C. Eldar, ‘‘Effi-
cient and interpretable deep blind image deblurring via algorithm
unrolling,’’ IEEE Trans. Comput. Imag. , vol. 6, pp. 666–681, 2020, doi:
10.1109/TCI.2020.2964202.
[53] P. Hall, ‘‘On the art and science of machine learning explanations,’’ 2018,
arXiv:1810.02909.
[54] A. Gaba, Z. Kaufman, J. Cheung, M. Shvakel, K. W. Hall, Y. Brun,
and C. X. Bearfield, ‘‘My model is unfair, do people even care? Visual
design affects trust and perceived bias in machine learning,’’ IEEE Trans.
Vis. Comput. Graphics, vol. 30, no. 1, pp. 327–337, Jan. 2024, doi:
10.1109/TVCG.2023.3327192.
[55] A. Chatzimparmpas, K. Kucher, and A. Kerren, ‘‘Visualization for trust
in machine learning revisited: The state of the field in 2023,’’ IEEE
Comput. Graph. Appl., vol. 44, no. 3, pp. 99–113, May 2024, doi:
10.1109/MCG.2024.3360881.
[56] A. Singh, S. Sengupta, and V. Lakshminarayanan, ‘‘Explainable deep
learning models in medical image analysis,’’ 2020, arXiv:2005.13799.
[57] R. Fernandez and N. Fetais, ‘‘Survey of information visualization tech-
niques for enhancing visual analysis,’’ in Proc. Int. Conf. Comput.
Appl. (ICCA), Sep. 2017, pp. 360–363, doi: 10.1109/COMAPP.2017.
8079755.[58] F. Cheng, V. Zouhar, R. S. M. Chan, D. Fürst, H. Strobelt, and
M. El-Assady, ‘‘Interactive analysis of LLMs using meaningful counter-
factuals,’’ 2024, arXiv:2405.00708.
[59] M. H. Lee, R. B. X. Ng, S. X. Choo, and S. Thilarajah, ‘‘Inter-
active example-based explanations to improve health Professionals’
onboarding with AI for human-AI collaborative decision making,’’ 2024,
arXiv:2409.15814.
[60] S. S. Y. Kim, E. A. Watkins, O. Russakovsky, R. Fong, and A. Monroy-
Hernández, ‘‘‘Help me help the AI’: Understanding how explainability
can support human-AI interaction,’’ in Proc. CHI Conf. Hum. Factors
Comput. Syst., 2023, pp. 1–17, doi: 10.1145/3544548.3581001.
[61] H. Chen and C. M. Mason, ‘‘Explainable AI (XAI) for constructing
a lexicon for classifying green energy jobs: A comparative analy-
sis of occupation, industry and location composition with traditional
energy jobs,’’ IEEE Access, vol. 12, pp. 142709–142720, 2024, doi:
10.1109/ACCESS.2024.3430317.
[62] R. Machlev, L. Heistrene, M. Perl, K. Y. Levy, J. Belikov,
S. Mannor, and Y. Levron, ‘‘Explainable artificial intelligence (XAI)
techniques for energy and power systems: Review, challenges and
opportunities,’’ Energy AI, vol. 9, Aug. 2022, Art. no. 100169, doi:
10.1016/j.egyai.2022.100169.
[63] P. L. Bommer, M. Kretschmer, A. Hedström, D. Bareeva, and
M. M.-C. Höhne, ‘‘Finding the right XAI method—A guide for the
evaluation and ranking of explainable AI methods in climate science,’’
Artif. Intell. Earth Syst., vol. 3, no. 3, Jul. 2024, Art. no. e230074, doi:
10.1175/aies-d-23-0074.1.
[64] H. Li, S. Vulova, A. D. Rocha, and B. Kleinschmit, ‘‘Spatio-temporal
feature attribution of European summer wildfires with explainable arti-
ficial intelligence (XAI),’’ Sci. Total Environ., vol. 916, Mar. 2024,
Art. no. 170330, doi: 10.1016/j.scitotenv.2024.170330.
[65] H. Khosravi, S. B. Shum, G. Chen, C. Conati, Y.-S. Tsai, J. Kay, S. Knight,
R. Martinez-Maldonado, S. Sadiq, and D. Ga ˆsević, ‘‘Explainable artifi-
cial intelligence in education,’’ Comput. Education: Artif. Intell., vol. 3,
Sep. 2022, Art. no. 100074, doi: 10.1016/j.caeai.2022.100074.
[66] A. Rachha and M. Seyam, ‘‘Explainable AI in education : Current
trends, challenges, and opportunities,’’ in Proc. SoutheastCon, Apr. 2023,
pp. 232–239, doi: 10.1109/SOUTHEASTCON51012.2023.10115140.
[67] Dave, ‘‘Explainable ai for personalized learning: Improving
student outcomes,’’ Int. J. Multidisciplinary Innov. Res. Methodol.,
vol. 2068, no. 2, pp. 198–207, 2024. [Online]. Available:
https://ijmirm.com/index.php/ijmirm/article/view/100
[68] S. Ghosh, M. S. Kamal, L. Chowdhury, B. Neogi, N. Dey, and
R. S. Sherratt, ‘‘Explainable AI to understand study interest of engineer-
ing students,’’ Edu. Inf. Technol., vol. 29, no. 4, pp. 4657–4672, Jul. 2023,
doi:10.1007/s10639-023-11943-x.
[69] V. U. Gongane, M. V. Munot, and A. D. Anuse, ‘‘A survey of explainable
AI techniques for detection of fake news and hate speech on social media
platforms,’’ J. Comput. Social Sci., vol. 7, no. 1, pp. 587–623, Mar. 2024,
doi:10.1007/s42001-024-00248-9.
[70] H. Mehta and K. Passi, ‘‘Social media hate speech detection using
explainable artificial intelligence (XAI),’’ Algorithms, vol. 15, no. 8,
p. 291, Aug. 2022, doi: 10.3390/a15080291.
[71] G. Joshi, A. Srivastava, B. Yagnik, M. Hasan, Z. Saiyed, L. A. Gabralla,
A. Abraham, R. Walambe, and K. Kotecha, ‘‘Explainable misinformation
detection across multiple social media platforms,’’ IEEE Access, vol. 11,
pp. 23634–23646, 2023, doi: 10.1109/ACCESS.2023.3251892.
[72] Y. Gong, L. Shang, and D. Wang, ‘‘Integrating social explanations into
explainable artificial intelligence (XAI) for combating misinformation:
Vision and challenges,’’ IEEE Trans. Computat. Social Syst., vol. 11,
no. 5, pp. 6705–6726, Oct. 2024, doi: 10.1109/TCSS.2024.3404236.
[73] W. Yang, Y. Wei, H. Wei, Y. Chen, G. Huang, X. Li, R. Li, N. Yao,
X. Wang, X. Gu, M. B. Amin, and B. Kang, ‘‘Survey on explainable AI:
From approaches, limitations and applications aspects,’’ Human-Centric
Intell. Syst., vol. 3, no. 3, pp. 161–188, Aug. 2023, doi: 10.1007/s44230-
023-00038-y.
[74] A. Chaddad, J. Peng, J. Xu, and A. Bouridane, ‘‘Survey of explainable AI
techniques in healthcare,’’ Sensors, vol. 23, no. 2, p. 634, Jan. 2023, doi:
10.3390/s23020634.
[75] D. Saraswat, P. Bhattacharya, A. Verma, V. K. Prasad, S. Tanwar,
G. Sharma, P. N. Bokoro, and R. Sharma, ‘‘Explainable AI for
healthcare 5.0: Opportunities and challenges,’’ IEEE Access, vol. 10,
pp. 84486–84517, 2022, doi: 10.1109/ACCESS.2022.3197671.
41138 VOLUME 13, 2025

## Page 29

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
[76] Y. Zhang, Y. Weng, and J. Lund, ‘‘Citation,’’ Appl. Explainable
Artif. Intell. Diagnosis Surg., vol. 12, no. 2, p. 237, Jan. 2022, doi:
10.3390/diagnostics12020237.
[77] S. Ali, F. Akhlaq, A. S. Imran, Z. Kastrati, S. M. Daudpota, and
M. Moosa, ‘‘The enlightening role of explainable artificial intel-
ligence in medical & healthcare domains: A systematic literature
review,’’ Comput. Biol. Med., vol. 166, Nov. 2023, Art. no. 107555, doi:
10.1016/j.compbiomed.2023.107555.
[78] J. Jung, H. Lee, H. Jung, and H. Kim, ‘‘Essential properties and expla-
nation effectiveness of explainable artificial intelligence in healthcare: A
systematic review,’’ Heliyon, vol. 9, no. 5, May 2023, Art. no. e16110,
doi:10.1016/j.heliyon.2023.e16110.
[79] A. M. Antoniadi, Y. Du, Y. Guendouz, L. Wei, C. Mazo, B. A. Becker,
and C. Mooney, ‘‘Current challenges and future opportunities for XAI in
machine learning-based clinical decision support systems: A systematic
review,’’ Appl. Sci., vol. 11, no. 11, May 2021, Art. no. 5088, doi:
10.3390/app11115088.
[80] S. Ahmed, M. Shamim Kaiser, M. S. Hossain, and K. Andersson, ‘‘A
comparative analysis of LIME and SHAP interpreters with explainable
ML-based diabetes predictions,’’ IEEE Access, early access, Jul. 3, 2024,
doi:10.1109/ACCESS.2024.3422319.
[81] B. Allen, ‘‘The promise of explainable AI in digital health for precision
medicine: A systematic review,’’ J. Personalized Med., vol. 14, no. 3,
p. 277, Mar. 2024, doi: 10.3390/jpm14030277.
[82] T. Hulsen, ‘‘Explainable artificial intelligence (XAI): Concepts and chal-
lenges in healthcare,’’ AI, vol. 4, no. 3, pp. 652–666, Aug. 2023, doi:
10.3390/ai4030034.
[83] Z. Sadeghi, R. Alizadehsani, M. A. Cifci, S. Kausar, R. Rehman,
P. Mahanta, P. K. Bora, A. Almasri, R. S. Alkhawaldeh, S. Hussain,
B. Alatas, A. Shoeibi, H. Moosaei, M. Hladík, S. Nahavandi, and
P. M. Pardalos, ‘‘A review of explainable artificial intelligence in health-
care,’’ Comput. Electr. Eng., vol. 118, Aug. 2024, Art. no. 109370, doi:
10.1016/j.compeleceng.2024.109370.
[84] P. Weber, K. V. Carl, and O. Hinz, ‘‘Applications of explainable artificial
intelligence in finance—A systematic review of finance, information
systems, and computer science literature,’’ Manage. Rev. Quart., vol. 74,
no. 2, pp. 867–907, Feb. 2023, doi: 10.1007/s11301-023-00320-0.
[85] T. Awosika, R. M. Shukla, and B. Pranggono, ‘‘Transparency and pri-
vacy: The role of explainable AI and federated learning in financial
fraud detection,’’ IEEE Access, vol. 12, pp. 64551–64560, 2024, doi:
10.1109/ACCESS.2024.3394528.
[86] R. Soundararajan and D. V. M. Shenbagaraman, ‘‘Enhancing financial
decision-making through explainable AI and blockchain integration:
Improving transparency and trust in predictive models,’’ Educ. Admin.,
Theory Pract., vol. 30, no. 4, pp. 9341–9351, May 2022. [Online]. Avail-
able: https://www.kuey.net/index.php/kuey/article/view/3672
[87] N. Bussmann, P. Giudici, D. Marinelli, and J. Papenbrock, ‘‘Explainable
AI in fintech risk management,’’ Frontiers Artif. Intell., vol. 3, p. 26,
Apr. 2020, doi: 10.3389/frai.2020.00026.
[88] Z. Zhang, H. A. Hamadi, E. Damiani, C. Y. Yeun, and F. Taher,
‘‘Explainable artificial intelligence applications in cyber security: State-
of-the-Art in research,’’ IEEE Access, vol. 10, pp. 93104–93139, 2022,
doi:10.1109/ACCESS.2022.3204051.
[89] S. Hariharan, R. R. Rejimol Robinson, R. R. Prasad, C. Thomas, and
N. Balakrishnan, ‘‘XAI for intrusion detection system: Comparing expla-
nations based on global and local scope,’’ J. Comput. Virol. Hacking
Techn., vol. 19, no. 2, pp. 217–239, Jul. 2022, doi: 10.1007/s11416-022-
00441-2.
[90] A. Šarčević, D. Pintar, M. Vranić, and A. Krajna, ‘‘Cybersecurity
knowledge extraction using XAI,’’ Appl. Sci., vol. 12, no. 17, p. 8669,
Aug. 2022, doi: 10.3390/app12178669.
[91] W. Saeed and C. Omlin, ‘‘Explainable AI (XAI): A systematic
meta-survey of current challenges and future opportunities,’’
Knowl.-Based Syst., vol. 263, Mar. 2023, Art. no. 110273, doi:
10.1016/j.knosys.2023.110273.
[92] P. Hacker, R. Krestel, S. Grundmann, and F. Naumann, ‘‘Explainable
AI under contract and tort law: Legal incentives and technical chal-
lenges,’’ Artif. Intell. Law, vol. 28, no. 4, pp. 415–439, Jan. 2020, doi:
10.1007/s10506-020-09260-6.
[93] K. M. Richmond, S. M. Muddamsetty, T. Gammeltoft-Hansen,
H. P. Olsen, and T. B. Moeslund, ‘‘Explainable AI and law: An
evidential survey,’’ Digit. Soc., vol. 3, no. 1, pp. 815–825, Dec. 2023,
doi:10.1007/s44206-023-00081-z.[94] D. Vale, A. El-Sharif, and M. Ali, ‘‘Explainable artificial intelligence
(XAI) post-hoc explainability methods: Risks and limitations in non-
discrimination law,’’ AI Ethics, vol. 2, no. 4, pp. 815–826, Mar. 2022, doi:
10.1007/s43681-022-00142-y.
[95] Docslib. (2017). Explainable Artificial Intelligence—The New Fron-
tier in Legal Informatics. Accessed: Nov. 12, 2024. [Online]. Avail-
able: https://docslib.org/doc/8414150/explainable-artificial-intelligence-
the-new-frontier-in-legal-informatics
[96] S. Lim. Judicial Decision-Making and Explainable Artificial
Intelligence. Accessed: Apr. 20, 2020. [Online]. Available:
https://papers.ssrn.com/sol3/papers.cfm?abstract_id=3856266
[97] A. Cartolano, A. Cuzzocrea, and G. Pilato, ‘‘Analyzing and assessing
explainable AI models for smart agriculture environments,’’ Multime-
dia Tools Appl., vol. 83, no. 12, pp. 37225–37246, Jan. 2024, doi:
10.1007/s11042-023-17978-z.
[98] M. Y. Shams, S. A. Gamel, and F. M. Talaat, ‘‘Enhancing crop recom-
mendation systems with explainable artificial intelligence: A study on
agricultural decision-making,’’ Neural Comput. Appl., vol. 36, no. 11,
pp. 5695–5714, Jan. 2024, doi: 10.1007/s00521-023-09391-2.
[99] M. Kisten, A. E.-S. Ezugwu, and M. O. Olusanya, ‘‘Explainable
artificial intelligence model for predictive maintenance in smart agri-
cultural facilities,’’ IEEE Access, vol. 12, pp. 24348–24367, 2024, doi:
10.1109/ACCESS.2024.3365586.
[100] S. F. A. Razak, S. Yogarayan, M. S. Sayeed, and M. I. F. M. Derafi,
‘‘Agriculture 5.0 and explainable AI for smart agriculture: A scoping
review,’’ Emerg. Sci. J., vol. 8, no. 2, pp. 744–760, Apr. 2024, doi:
10.28991/esj-2024-08-02-024.
[101] H. Chandra, P. M. Pawar, R. Elakkiya, P. S. Tamizharasan,
R. Muthalagu, and A. Panthakkan, ‘‘Explainable AI for soil fertility
prediction,’’ IEEE Access, vol. 11, pp. 97866–97878, 2023, doi:
10.1109/ACCESS.2023.3311827.
[102] F. Poursabzi-Sangdeh, D. G. Goldstein, J. M. Hofman, J. W. W. Vaughan,
and H. Wallach, ‘‘Manipulating and measuring model interpretability,’’
2018, arXiv:1802.07810.
[103] S. McGrath, P. Mehta, A. Zytek, I. Lage, and H. Lakkaraju, ‘‘When does
uncertainty matter?: Understanding the impact of predictive uncertainty
in ML assisted decision making,’’ 2020, arXiv:2011.06167.
[104] F. Doshi-Velez and B. Kim, ‘‘Towards a rigorous science of interpretable
machine learning,’’ 2017, arXiv:1702.08608.
[105] R. F. Mello, E. Freitas, F. D. Pereira, L. Cabral, P. Tedesco, and
G. Ramalho, ‘‘Education in the age of generative AI: Context and recent
developments,’’ 2023, arXiv:2309.12332.
[106] R. A. Shams, D. Zowghi, and M. Bano, ‘‘Challenges and solutions in AI
for all,’’ 2023, arXiv:2307.10600.
[107] E. Small, Y. Xuan, D. Hettiachchi, and K. Sokol, ‘‘Helpful, misleading
or confusing: How humans perceive fundamental building blocks of
artificial intelligence explanations,’’ 2023, arXiv:2303.00934.
[108] J. Chen and V. Storchan, ‘‘Seven challenges for harmonizing explainabil-
ity requirements,’’ 2021, arXiv:2108.05390.
[109] T. Senevirathna, V. Hoa La, S. Marchal, B. Siniarski, M. Liyanage, and
S. Wang, ‘‘A survey on XAI for 5G and beyond security: Technical
aspects, challenges and research directions,’’ 2022, arXiv:2204.12822.
[110] V. Sivaraman, L. A. Bukowski, J. Levin, J. M. Kahn, and A. Perer,
‘‘Ignore, trust, or negotiate: Understanding clinician acceptance
of AI-based treatment recommendations in health care,’’ in Proc.
CHI Conf. Hum. Factors Comput. Syst., Apr. 2023, pp. 1–18, doi:
10.1145/3544548.3581075.
[111] V. Chen, Q. V. Liao, J. W. Vaughan, and G. Bansal, ‘‘Understanding the
role of human intuition on reliance in human-AI decision-making with
explanations,’’ Proc. ACM Hum.-Comput. Interact. , vol. 7, no. CSCW2,
pp. 1–32, Sep. 2023, doi: 10.1145/3610219.
[112] W. J. Murdoch, C. Singh, K. Kumbier, R. Abbasi-Asl, and B. Yu, ‘‘Defini-
tions, methods, and applications in interpretable machine learning,’’ Proc.
Nat. Acad. Sci. USA, vol. 116, no. 44, pp. 22071–22080, Oct. 2019, doi:
10.1073/pnas.1900654116.
[113] Y. Alufaisan, M. Kantarcioglu, and Y. Zhou, ‘‘Robust transparency
against model inversion attacks,’’ IEEE Trans. Dependable
Secure Comput., vol. 18, no. 5, pp. 2061–2073, Sep. 2021, doi:
10.1109/TDSC.2020.3019508.
[114] J. Cobbe, M. S. A. Lee, and J. Singh, ‘‘Reviewable automated decision-
making: A framework for accountable algorithmic systems,’’ 2021,
arXiv:2102.04201.
VOLUME 13, 2025 41139

## Page 30

K. Kalasampath et al.: Literature Review on Applications of Explainable Artificial Intelligence (XAI)
[115] M. Ghassemi, L. Oakden-Rayner, and A. L. Beam, ‘‘The false hope of
current approaches to explainable artificial intelligence in health care,’’
Lancet Digit. Health, vol. 3, no. 11, pp. e745–e750, Nov. 2021, doi:
10.1016/s2589-7500(21)00208-9.
[116] A. Saranya and R. Subhashini, ‘‘A systematic review of explainable
artificial intelligence models and applications: Recent developments and
future trends,’’ Decis. Anal. J., vol. 7, Jun. 2023, Art. no. 100230, doi:
10.1016/j.dajour.2023.100230.
[117] S. K. Sharma. (Sep. 9, 2024). Explainable AI (XAI): Model Interpretabil-
ity, Feature Attribution, and Model Explainability. [Online]. Available:
https://shsarv.medium.com/explainable-ai-xai-8318a4f11ec0
[118] P. Angelov, E. Soares, R. Jiang, N. I. Arnold, and P. M. Atkinson,
‘‘Explainable artificial intelligence: An analytical review,’’ WIREs Data
Mining Knowl. Discovery, vol. 11, no. 5, pp. 1–13, Jul. 2021, doi:
10.1002/widm.1424.
[119] Y. Okada, Y. Ning, and M. E. H. Ong, ‘‘Explainable artificial intelligence
in emergency medicine: An overview,’’ Clin. Experim. Emergency Med.,
vol. 10, no. 4, pp. 354–362, Nov. 2023, doi: 10.15441/ceem.23.145.
[120] N. Fulton and A. Platzer, ‘‘Safe AI for CPS (invited Paper),’’ in Proc.
IEEE Int. Test Conf. (ITC), Phoenix, AZ, USA, 2018, pp. 1–7, doi:
10.1109/TEST.2018.8624774.
KHUSHI KALASAMPATH is currently pursu-
ing the integrated Master of Technology degree
in computer science and engineering with Vel-
lore Institute of Technology, Vellore, Tamil Nadu,
India. Her research interests include deep learning,
machine learning, artificial intelligence, and data
analytics. In addition to her academic pursuits, she
has also worked on several hands-on projects, her
work reflects her deep understanding of compu-
tational models and their real-world applications.
Additionally, she has contributed to multiple research articles, further show-
casing her commitment to advancing knowledge in the field of computer
science and engineering.
K. N. SPOORTHI is currently pursuing the Bach-
elor of Technology (B.Tech.) degree in computer
science and engineering with Vellore Institute of
Technology (VIT), Vellore, Tamil Nadu, India.
She began her academic journey at VIT, in 2022,
actively engaging in coursework and projects
related to her field of study. Her academic and pro-
fessional research interests include data science,
machine learning, and artificial intelligence, with
proficiency in Python, Java, C++, and JavaScript.
Beyond academics, she has worked in the PR and sponsorship departments
for technical and social entrepreneurship clubs, leveraging her organizational
and interpersonal skills to foster meaningful collaborations.
SREEPARVATHY SAJEEV is currently pursuing
the Bachelor of Technology (B.Tech.) degree in
computer science and engineering with Vellore
Institute of Technology (VIT), Vellore, Tamil
Nadu, India. She began her academic journey,
in 2022, and has since developed a keen inter-
est in artificial intelligence, machine learning, and
data science. With hands-on experience in Python,
Power BI, SQL, and React.js, she has engaged in
various projects that apply these technologies to
solve real-world problems. Additionally, she has demonstrated leadership
and organizational skills as a Board Member of the Debate Society and a
Core Member of ACM VIT, where she has played a key role in managing
initiatives and fostering collaborations.
SAHIL SARMA KUPPA is currently pursuing
the Bachelor of Technology degree in computer
science and engineering with Vellore Institute of
Technology, Vellore, Tamil Nadu, India. He has
found himself drawn to areas like networking,
cybersecurity, machine learning, and business
development, with additional interests in video
editing using DaVinci Resolve, automation sys-
tems, financial trading, and stock market analysis.
Beyond academics, he is an active member of the
NGO Juvenile Care, where he contributes to initiatives aimed at empowering
and supporting underprivileged children.
KAVYA AJAY is currently pursuing the Bach-
elor of Technology degree in computer science
and engineering with Vellore Institute of Tech-
nology (VIT), Vellore, Tamil Nadu, India. With
a strong focus on web development and artificial
intelligence, she is actively involved in research
and development. She is currently working on
projects and research papers exploring innova-
tive AI applications and user-centric web design.
A passionate participant in hackathons, she excels
in problem-solving and collaboration. As an Executive Member of Toast-
masters International, she is dedicated to refining her leadership and public
speaking skills, combining technical expertise with effective communication
to drive impactful solutions.
ANGULAKSHMI MARUTHAMUTHU received
the Bachelor of Engineering degree in computer
science from Bharathithasan University, in 2003,
the Master of Engineering degree in computer
science from Anna University, in 2009, and the
Ph.D. degree in information technology from Vel-
lore Institute of Technology, in 2018. She has been
an Associate Professor Grade 1 with the School
of Computer Science Engineering and Information
Systems, Vellore Institute of Technology, Vellore,
India, since 2009. She has contributed many research papers in reputed
journals, conferences, and books. Her research interests include image pro-
cessing, machine learning, and deep learning techniques.
41140 VOLUME 13, 2025

