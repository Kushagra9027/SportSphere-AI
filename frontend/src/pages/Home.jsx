import { motion } from "framer-motion";
import { useNavigate } from "react-router-dom";
import { useEffect, useState } from "react";
import "@fontsource/oswald";

import api from "../services/api";

import sportsBg from "../assets/sports.jpg";
import cricketImg from "../assets/cricket.jpg";
import footballImg from "../assets/football.jpg";

function Home() {
    const navigate = useNavigate();


    const [news, setNews] = useState([]);

    useEffect(() => {
        api.get("/news/sports-news")
            .then((res) => {
                setNews(res.data.news || []);
            })
            .catch((err) => {
                console.log(err);
            });
    }, []);


    return (
        <div
            className="
        relative
        min-h-screen
        overflow-hidden
        flex
        items-center
        justify-center
        "
        >
            {/* Animated Background */}
            <motion.div
                animate={{
                    scale: [1, 1.08, 1],
                }}
                transition={{
                    duration: 15,
                    repeat: Infinity,
                    ease: "easeInOut",
                }}
                className="absolute inset-0"
            >
                <img
                    src={sportsBg}
                    alt="Sports Background"
                    className="w-full h-full object-cover"
                />
            </motion.div>

            {/* Overlay */}
            <div className="absolute inset-0 bg-blue-950/80" />

            {/* Glow Blob 1 */}
            <motion.div
                animate={{
                    y: [0, -40, 0],
                    x: [0, 30, 0],
                }}
                transition={{
                    duration: 8,
                    repeat: Infinity,
                    ease: "easeInOut",
                }}
                className="
            absolute
            w-96
            h-96
            bg-blue-500/20
            blur-3xl
            rounded-full
            top-20
            left-10
            "
            />

            {/* Glow Blob 2 */}
            <motion.div
                animate={{
                    y: [0, 30, 0],
                    x: [0, -20, 0],
                }}
                transition={{
                    duration: 10,
                    repeat: Infinity,
                    ease: "easeInOut",
                }}
                className="
            absolute
            w-80
            h-80
            bg-cyan-400/10
            blur-3xl
            rounded-full
            bottom-20
            right-10
            "
            />

            <div
                className="
            relative
            z-10
            w-full
            max-w-7xl
            px-6
            grid
            lg:grid-cols-3
            gap-8
            items-center
            "
            >
                {/* LEFT SIDE */}
                <div className="lg:col-span-2 text-center text-white">
                    <motion.h1
                        initial={{ opacity: 0, y: 80 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{ duration: 1 }}
                        className="
                    text-6xl
                    md:text-7xl
                    font-extrabold
                    "
                    >
                        SportSphere AI
                    </motion.h1>

                    <motion.p
                        initial={{ opacity: 0, y: 50 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{
                            duration: 1,
                            delay: 0.3,
                        }}
                        className="
                    mt-6
                    text-xl
                    md:text-2xl
                    text-blue-200
                    "
                    >
                        The Future of Sports Analytics
                    </motion.p>

                    <motion.p
                        initial={{ opacity: 0, y: 50 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{
                            duration: 1,
                            delay: 0.6,
                        }}
                        className="
                    mt-6
                    max-w-3xl
                    mx-auto
                    text-lg
                    text-blue-100
                    "
                    >
                        AI-powered predictions, player insights,
                        performance analytics and match intelligence
                        across multiple sports.
                    </motion.p>

                    <motion.p
                        initial={{ opacity: 0 }}
                        animate={{ opacity: 1 }}
                        transition={{
                            delay: 0.8,
                        }}
                        className="
                    mt-8
                    text-blue-300
                    uppercase
                    tracking-[0.3em]
                    text-sm
                    "
                    >
                        Available Sports
                    </motion.p>

                    <motion.div
                        initial={{ opacity: 0, y: 50 }}
                        animate={{ opacity: 1, y: 0 }}
                        transition={{
                            duration: 1,
                            delay: 1,
                        }}
                        className="
                    mt-6
                    flex
                    justify-center
                    gap-4
                    flex-wrap
                    "
                    >
                        {/* Cricket */}
                        <motion.div
                            whileHover={{
                                scale: 1.05,
                                y: -5,
                            }}
                            onClick={() => navigate("/prediction")}
                            className="
                        w-52
                        overflow-hidden
                        rounded-2xl
                        bg-white/10
                        backdrop-blur-md
                        border
                        border-white/20
                        cursor-pointer
                        shadow-xl
                        "
                        >
                            <img
                                src={cricketImg}
                                alt="Cricket"
                                className="
                            h-24
                            w-full
                            object-cover
                            "
                            />

                            <div className="px-3 py-2 text-left">
                                <h2 className="text-lg font-bold">
                                    Cricket
                                </h2>

                                <div
                                    className="
                                mt-2
                                inline-block
                                px-2
                                py-0.5
                                rounded-full
                                bg-green-500/20
                                text-green-300
                                text-[10px]
                                font-semibold
                                "
                                >
                                    LIVE NOW
                                </div>
                            </div>
                        </motion.div>

                        {/* Football */}
                        <motion.div
                            whileHover={{
                                scale: 1.05,
                                y: -5,
                            }}
                            className="
                        w-52
                        overflow-hidden
                        rounded-2xl
                        bg-white/10
                        backdrop-blur-md
                        border
                        border-white/20
                        shadow-xl
                        "
                        >
                            <img
                                src={footballImg}
                                alt="Football"
                                className="
                            h-24
                            w-full
                            object-cover
                            "
                            />

                            <div className="px-3 py-2 text-left">
                                <h2 className="text-lg font-bold">
                                    Football
                                </h2>

                                <div
                                    className="
                                mt-2
                                inline-block
                                px-2
                                py-0.5
                                rounded-full
                                bg-blue-500/20
                                text-blue-300
                                text-[10px]
                                font-semibold
                                "
                                >
                                    COMING SOON
                                </div>
                            </div>
                        </motion.div>
                    </motion.div>
                </div>

                {/* NEWS PANEL */}
                <motion.div
                    initial={{ opacity: 0, x: 50 }}
                    animate={{ opacity: 1, x: 0 }}
                    transition={{ delay: 1.2 }}
                    className="
    bg-white/10
    backdrop-blur-md
    border
    border-white/20
    rounded-3xl
    p-5
    text-white
    h-[550px]
    overflow-y-auto
    "
                >
                    <h2 className="text-3xl font-bold mb-5">
                        Latest Sports News
                    </h2>

                    <div className="space-y-5">
                        {news.length > 0 ? (
                            news.slice(0, 10).map((item, index) => (
                                <motion.a
                                    whileHover={{
                                        scale: 1.02,
                                        y: -2,
                                    }}
                                    key={index}
                                    href={item.url}
                                    target="_blank"
                                    rel="noreferrer"
                                    className="
                    block
                    overflow-hidden
                    rounded-2xl
                    bg-white/5
                    border
                    border-white/10
                    hover:bg-white/10
                    transition-all
                    duration-300
                    "
                                >
                                    {item.image && (
                                        <img
                                            src={item.image}
                                            alt={item.title}
                                            className="
                            w-full
                            h-40
                            object-cover
                            "
                                        />
                                    )}

                                    <div className="p-4">
                                        <h3
                                            className="
                            font-semibold
                            text-sm
                            leading-6
                            line-clamp-3
                            "
                                        >
                                            {item.title}
                                        </h3>

                                        <div
                                            className="
                            mt-3
                            flex
                            items-center
                            justify-between
                            "
                                        >
                                            <span
                                                className="
                                text-xs
                                text-blue-200
                                "
                                            >
                                                {item.source}
                                            </span>

                                            <span
                                                className="
                                text-[10px]
                                px-2
                                py-1
                                rounded-full
                                bg-blue-500/20
                                text-blue-300
                                "
                                            >
                                                SPORTS
                                            </span>
                                        </div>
                                    </div>
                                </motion.a>
                            ))
                        ) : (
                            <div
                                className="
                text-center
                text-blue-200
                mt-20
                "
                            >
                                Loading latest sports news...
                            </div>
                        )}
                    </div>
                </motion.div>
            </div>
        </div>
    );


}

export default Home;
